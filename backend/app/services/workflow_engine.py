from typing import Dict, List, Any, Optional, TypedDict
from langgraph.graph import StateGraph
from typing import TypedDict, Dict, Any, List, Optional
from dataclasses import dataclass
import json
import asyncio
from datetime import datetime

from app.services.agent_factory import Agent, AgentTeam, agent_factory
from app.services.llm_service import llm_service
from app.services.langsmith_tracer import langsmith_tracer
from app.core.config import settings


class CollaborationState(TypedDict):
    """State for the collaboration workflow."""
    user_message: str
    initial_response: Dict[str, Any]
    critique: Dict[str, Any]
    refined_response: Dict[str, Any]
    final_response: Dict[str, Any]
    agent_responses: List[Dict[str, Any]]
    iteration_count: int
    max_iterations: int
    quality_threshold: float
    quality_score: float
    trace_id: Optional[str]
    metadata: Dict[str, Any]


@dataclass
class WorkflowResult:
    """Result of a collaboration workflow execution."""
    final_response: str
    agent_responses: List[Dict[str, Any]]
    iterations_performed: int
    total_tokens: int
    total_cost: float
    trace_id: Optional[str]
    metadata: Dict[str, Any]


class LangGraphWorkflowEngine:
    """LangGraph-based workflow engine for multi-agent collaboration."""
    
    def __init__(self):
        self.workflow_graph = None
        self._build_workflow()
    
    def _build_workflow(self):
        """Build the collaboration workflow graph."""
        # Create the state graph
        workflow = StateGraph(CollaborationState)
        
        # Add nodes for each step
        workflow.add_node("initial_response", self._generate_initial_response)
        workflow.add_node("critique_response", self._critique_response)
        workflow.add_node("evaluate_quality", self._evaluate_quality)
        workflow.add_node("refine_response", self._refine_response)
        workflow.add_node("synthesize_final", self._synthesize_final_response)
        
        # Set entry point
        workflow.set_entry_point("initial_response")
        
        # Add edges
        workflow.add_edge("initial_response", "critique_response")
        workflow.add_edge("critique_response", "evaluate_quality")
        
        # Conditional edge based on quality evaluation
        workflow.add_conditional_edges(
            "evaluate_quality",
            self._should_refine,
            {
                "refine": "refine_response",
                "synthesize": "synthesize_final"
            }
        )
        
        workflow.add_edge("refine_response", "critique_response")
        workflow.add_edge("synthesize_final", "__end__")
        
        # Compile the workflow
        self.workflow_graph = workflow.compile()
    
    async def _generate_initial_response(self, state: CollaborationState) -> CollaborationState:
        """Generate initial response from responder agent."""
        responder = state["metadata"]["agents"].get_agent("responder")
        if not responder:
            raise ValueError("No responder agent available")
        
        # Log agent execution start
        workflow_run = state["metadata"].get("workflow_run")
        
        result = await responder.generate_response(state["user_message"])
        
        # Log to LangSmith if enabled
        if langsmith_tracer.enabled and workflow_run:
            langsmith_tracer.log_agent_execution(
                agent_role="responder",
                inputs={"user_message": state["user_message"]},
                outputs=result,
                parent_run=workflow_run,
                metadata={"agent_id": responder.agent_id}
            )
        
        state["initial_response"] = result
        state["agent_responses"].append(result)
        
        return state
    
    async def _critique_response(self, state: CollaborationState) -> CollaborationState:
        """Generate critique of the current response."""
        critic = state["metadata"]["agents"].get_agent("critic")
        if not critic:
            # If no critic, assign a default quality score
            state["critique"] = {
                "response": "No critic agent available - using default evaluation",
                "quality_score": 8.0
            }
            return state
        
        # Get the response to critique
        response_to_critique = (
            state.get("refined_response", {}).get("response") or 
            state.get("initial_response", {}).get("response", "")
        )
        
        critique_result = await critic.critique_response(
            state["user_message"], 
            response_to_critique
        )
        
        # Extract quality score from critique
        quality_score = self._extract_quality_score(critique_result.get("response", ""))
        critique_result["quality_score"] = quality_score
        
        state["critique"] = critique_result
        state["agent_responses"].append(critique_result)
        
        return state
    
    async def _evaluate_quality(self, state: CollaborationState) -> CollaborationState:
        """Evaluate the quality of the current response."""
        critique = state.get("critique", {})
        quality_score = critique.get("quality_score", 0.0)
        
        state["quality_score"] = quality_score
        state["iteration_count"] = state.get("iteration_count", 0)
        
        return state
    
    def _should_refine(self, state: CollaborationState) -> str:
        """Determine if response should be refined or finalized."""
        quality_score = state.get("quality_score", 0.0)
        iteration_count = state.get("iteration_count", 0)
        max_iterations = state.get("max_iterations", settings.MAX_ITERATIONS)
        quality_threshold = state.get("quality_threshold", settings.QUALITY_THRESHOLD)
        
        # Refine if quality is below threshold and we haven't hit max iterations
        if quality_score < quality_threshold and iteration_count < max_iterations:
            return "refine"
        else:
            return "synthesize"
    
    async def _refine_response(self, state: CollaborationState) -> CollaborationState:
        """Refine the response based on critique."""
        refiner = state["metadata"]["agents"].get_agent("refiner")
        if not refiner:
            # If no refiner, skip refinement
            state["refined_response"] = state["initial_response"]
            state["iteration_count"] += 1
            return state
        
        initial_response = state["initial_response"].get("response", "")
        critique_text = state["critique"].get("response", "")
        
        refined_result = await refiner.refine_response(
            state["user_message"],
            initial_response,
            critique_text
        )
        
        state["refined_response"] = refined_result
        state["agent_responses"].append(refined_result)
        state["iteration_count"] += 1
        
        return state
    
    async def _synthesize_final_response(self, state: CollaborationState) -> CollaborationState:
        """Synthesize the final response."""
        synthesizer = state["metadata"]["agents"].get_agent("synthesizer")
        
        if not synthesizer:
            # If no synthesizer, use the best available response
            final_response = (
                state.get("refined_response") or 
                state.get("initial_response", {})
            )
        else:
            # Collect all relevant responses for synthesis
            responses_for_synthesis = []
            
            if "initial_response" in state:
                responses_for_synthesis.append(state["initial_response"])
            
            if "refined_response" in state:
                responses_for_synthesis.append(state["refined_response"])
            
            final_response = await synthesizer.synthesize_responses(
                state["user_message"],
                responses_for_synthesis
            )
        
        state["final_response"] = final_response
        state["agent_responses"].append(final_response)
        
        return state
    
    def _extract_quality_score(self, critique_text: str) -> float:
        """Extract quality score from critique text."""
        try:
            # Look for "Score: X" pattern
            lines = critique_text.split('\n')
            for line in lines:
                if line.strip().lower().startswith('score:'):
                    score_part = line.split(':', 1)[1].strip()
                    # Extract number from score part
                    import re
                    numbers = re.findall(r'\d+(?:\.\d+)?', score_part)
                    if numbers:
                        score = float(numbers[0])
                        return min(max(score, 1.0), 10.0)  # Clamp between 1-10
        except:
            pass
        
        # Default score if extraction fails
        return 7.0
    
    async def execute_collaboration(
        self,
        user_message: str,
        agent_team: AgentTeam,
        max_iterations: Optional[int] = None,
        quality_threshold: Optional[float] = None,
        trace_id: Optional[str] = None
    ) -> WorkflowResult:
        """Execute the collaboration workflow."""
        if not self.workflow_graph:
            raise RuntimeError("Workflow graph not initialized")
        
        # Start LangSmith tracing if enabled
        workflow_inputs = {
            "user_message": user_message,
            "max_iterations": max_iterations or settings.MAX_ITERATIONS,
            "quality_threshold": quality_threshold or settings.QUALITY_THRESHOLD,
            "team_roles": list(agent_team.get_roles())
        }
        
        async with langsmith_tracer.trace_workflow("multi_agent_collaboration", workflow_inputs) as workflow_run:
            # Initialize state
            initial_state: CollaborationState = {
                "user_message": user_message,
                "initial_response": {},
                "critique": {},
                "refined_response": {},
                "final_response": {},
                "agent_responses": [],
                "iteration_count": 0,
                "max_iterations": max_iterations or settings.MAX_ITERATIONS,
                "quality_threshold": quality_threshold or settings.QUALITY_THRESHOLD,
                "quality_score": 0.0,
                "trace_id": trace_id,
                "metadata": {
                    "agents": agent_team,
                    "start_time": datetime.utcnow().isoformat(),
                    "workflow_run": workflow_run
                }
            }
            
            try:
                # Execute the workflow
                final_state = await self.workflow_graph.ainvoke(initial_state)
                
                # Calculate totals
                total_tokens = sum(resp.get("total_tokens", 0) for resp in final_state["agent_responses"])
                total_cost = sum(resp.get("cost", 0.0) for resp in final_state["agent_responses"])
                
                # Extract final response text
                final_response_text = final_state["final_response"].get("response", "")
                
                # Log to LangSmith if tracing is enabled
                if langsmith_tracer.enabled and workflow_run:
                    langsmith_trace_id = langsmith_tracer.log_workflow_execution(
                        workflow_name="multi_agent_collaboration",
                        inputs=workflow_inputs,
                        outputs={
                            "final_response": final_response_text,
                            "iterations": final_state["iteration_count"],
                            "total_tokens": total_tokens,
                            "total_cost": total_cost
                        },
                        agent_runs=final_state["agent_responses"],
                        metadata={
                            "quality_score": final_state.get("quality_score", 0.0),
                            "team_composition": list(agent_team.get_roles())
                        }
                    )
                    if langsmith_trace_id:
                        trace_id = langsmith_trace_id
                
                return WorkflowResult(
                    final_response=final_response_text,
                    agent_responses=final_state["agent_responses"],
                    iterations_performed=final_state["iteration_count"],
                    total_tokens=total_tokens,
                    total_cost=total_cost,
                    trace_id=trace_id,
                    metadata=final_state["metadata"]
                )
                
            except Exception as e:
                # Log error to LangSmith if tracing is enabled
                if langsmith_tracer.enabled and workflow_run:
                    workflow_run.end(error=str(e))
                raise Exception(f"Workflow execution failed: {str(e)}")


# Global workflow engine instance
workflow_engine = LangGraphWorkflowEngine()