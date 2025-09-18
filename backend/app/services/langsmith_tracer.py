import os
from typing import Optional, Dict, Any
from langsmith import Client
from langsmith.run_trees import RunTree
from app.core.config import settings
import asyncio
from contextlib import asynccontextmanager


class LangSmithTracer:
    """LangSmith integration for tracing multi-agent workflows."""
    
    def __init__(self):
        self.client: Optional[Client] = None
        self.enabled = settings.LANGSMITH_TRACING and settings.LANGSMITH_API_KEY
        
        if self.enabled:
            try:
                self.client = Client(
                    api_key=settings.LANGSMITH_API_KEY,
                    api_url="https://api.smith.langchain.com"
                )
                # Set environment variables for LangSmith
                os.environ["LANGCHAIN_TRACING_V2"] = "true"
                os.environ["LANGCHAIN_API_KEY"] = settings.LANGSMITH_API_KEY
                os.environ["LANGCHAIN_PROJECT"] = settings.LANGSMITH_PROJECT
            except Exception as e:
                print(f"Failed to initialize LangSmith client: {e}")
                self.enabled = False
    
    def create_run(
        self,
        name: str,
        run_type: str = "chain",
        inputs: Optional[Dict[str, Any]] = None,
        session_name: Optional[str] = None,
        parent_run_id: Optional[str] = None
    ) -> Optional[RunTree]:
        """Create a new run in LangSmith."""
        if not self.enabled or not self.client:
            return None
        
        try:
            run = RunTree(
                name=name,
                run_type=run_type,
                inputs=inputs or {},
                session_name=session_name or "ai-collaboration-session"
            )
            
            if parent_run_id:
                run.parent_run_id = parent_run_id
            
            return run
        except Exception as e:
            print(f"Failed to create LangSmith run: {e}")
            return None
    
    def log_agent_execution(
        self,
        agent_role: str,
        inputs: Dict[str, Any],
        outputs: Dict[str, Any],
        parent_run: Optional[RunTree] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[RunTree]:
        """Log individual agent execution."""
        if not self.enabled:
            return None
        
        try:
            run_name = f"agent_{agent_role}"
            
            # Create child run with proper parent relationship
            if parent_run:
                run = parent_run.create_child(
                    name=run_name,
                    run_type="llm",
                    inputs=inputs,
                    outputs=outputs
                )
            else:
                run = RunTree(
                    name=run_name,
                    run_type="llm",
                    inputs=inputs,
                    outputs=outputs,
                    session_name="ai-collaboration-session"
                )
            
            if metadata:
                run.extra = metadata
            
            # Post the run to LangSmith
            run.post()
            return run
            
        except Exception as e:
            print(f"Failed to log agent execution: {e}")
            return None
    
    def log_workflow_execution(
        self,
        workflow_name: str,
        inputs: Dict[str, Any],
        outputs: Dict[str, Any],
        agent_runs: list,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        """Log complete workflow execution with all agent runs."""
        if not self.enabled:
            return None
        
        try:
            # Create main workflow run
            workflow_run = RunTree(
                name=workflow_name,
                run_type="chain",
                inputs=inputs,
                outputs=outputs,
                session_name="ai-collaboration-session"
            )
            
            if metadata:
                workflow_run.extra = metadata
            
            # Post workflow run first to establish hierarchy
            workflow_run.post()
            
            # Log all agent runs as children using proper child creation
            for agent_run_data in agent_runs:
                try:
                    agent_run = workflow_run.create_child(
                        name=f"agent_{agent_run_data.get('agent_role', 'unknown')}",
                        run_type="llm",
                        inputs={
                            "prompt": agent_run_data.get("inputs", {}),
                            "model": agent_run_data.get("model_id", ""),
                        },
                        outputs={
                            "response": agent_run_data.get("response", ""),
                            "tokens": agent_run_data.get("total_tokens", 0),
                            "cost": agent_run_data.get("cost", 0.0)
                        }
                    )
                    agent_run.post()
                except Exception as e:
                    print(f"Failed to log individual agent run: {e}")
                    continue
            
            return str(workflow_run.id)
            
        except Exception as e:
            print(f"Failed to log workflow execution: {e}")
            return None
    
    @asynccontextmanager
    async def trace_workflow(self, workflow_name: str, inputs: Dict[str, Any]):
        """Context manager for tracing workflow execution."""
        if not self.enabled:
            yield None
            return
        
        workflow_run = None
        try:
            workflow_run = RunTree(
                name=workflow_name,
                run_type="chain",
                inputs=inputs,
                session_name="ai-collaboration-session"
            )
            # Start the run immediately to establish proper hierarchy
            workflow_run.post()
            
            yield workflow_run
            
        except Exception as e:
            print(f"Error in workflow tracing: {e}")
            if workflow_run:
                try:
                    workflow_run.end(error=str(e))
                    workflow_run.patch()
                except:
                    pass
            yield None
        finally:
            if workflow_run:
                try:
                    # End the run with success
                    workflow_run.end()
                    workflow_run.patch()
                except Exception as e:
                    print(f"Failed to finalize workflow run: {e}")
    
    def get_trace_url(self, trace_id: str) -> Optional[str]:
        """Generate trace URL for LangSmith dashboard."""
        if not self.enabled or not trace_id:
            return None
        
        return f"https://smith.langchain.com/projects/{settings.LANGSMITH_PROJECT}/traces/{trace_id}"
    
    def create_session(self, session_name: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Create a new tracing session."""
        if not self.enabled or not self.client:
            return False
        
        try:
            # Sessions are automatically created when runs are posted
            return True
        except Exception as e:
            print(f"Failed to create session: {e}")
            return False


# Global tracer instance
langsmith_tracer = LangSmithTracer()