"""
Export service for conversations - supports JSON, Markdown, and text formats.
"""

import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.models import Conversation, Message, Team, Agent
from app.models.schemas import ConversationResponse, MessageResponse


class ExportService:
    """Service for exporting conversations in various formats."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_conversation_with_details(self, conversation_id: int) -> Optional[Dict[str, Any]]:
        """Get conversation with all related data for export."""
        stmt = (
            select(Conversation)
            .options(
                selectinload(Conversation.messages),
                selectinload(Conversation.team).selectinload(Team.agents)
            )
            .where(Conversation.id == conversation_id)
        )
        result = await self.db.execute(stmt)
        conversation = result.scalar_one_or_none()
        
        if not conversation:
            return None

        # Convert to dict with all related data
        conversation_data = {
            "id": conversation.id,
            "title": conversation.title,
            "user_message": conversation.user_message,
            "final_response": conversation.final_response,
            "status": conversation.status,
            "token_count": conversation.token_count,
            "cost": conversation.cost,
            "created_at": conversation.created_at.isoformat() if conversation.created_at else None,
            "updated_at": conversation.updated_at.isoformat() if conversation.updated_at else None,
            "team": None,
            "messages": []
        }

        # Add team information if available
        if conversation.team:
            conversation_data["team"] = {
                "id": conversation.team.id,
                "name": conversation.team.name,
                "description": conversation.team.description,
                "agents": [
                    {
                        "id": agent.id,
                        "role": agent.role,
                        "model": agent.model,
                        "system_prompt": agent.system_prompt,
                        "temperature": agent.temperature,
                        "max_tokens": agent.max_tokens
                    }
                    for agent in conversation.team.agents
                ]
            }

        # Add messages
        for message in conversation.messages:
            message_data = {
                "id": message.id,
                "agent_name": message.agent_name,
                "content": message.content,
                "message_type": message.message_type,
                "token_count": message.token_count,
                "cost": message.cost,
                "metadata": json.loads(message.metadata_json) if message.metadata_json else {},
                "created_at": message.created_at.isoformat() if message.created_at else None
            }
            conversation_data["messages"].append(message_data)

        # Sort messages by creation time
        conversation_data["messages"].sort(key=lambda x: x["created_at"] or "")

        return conversation_data

    async def export_to_json(self, conversation_id: int, pretty: bool = True) -> Optional[str]:
        """Export conversation to JSON format."""
        conversation_data = await self.get_conversation_with_details(conversation_id)
        if not conversation_data:
            return None

        # Add export metadata
        export_data = {
            "export_format": "json",
            "export_date": datetime.utcnow().isoformat(),
            "version": "1.0",
            "conversation": conversation_data
        }

        if pretty:
            return json.dumps(export_data, indent=2, ensure_ascii=False)
        else:
            return json.dumps(export_data, ensure_ascii=False)

    async def export_to_markdown(self, conversation_id: int) -> Optional[str]:
        """Export conversation to Markdown format."""
        conversation_data = await self.get_conversation_with_details(conversation_id)
        if not conversation_data:
            return None

        markdown_content = []

        # Header
        markdown_content.append(f"# {conversation_data['title']}")
        markdown_content.append("")
        
        # Metadata
        markdown_content.append("## Conversation Details")
        markdown_content.append("")
        markdown_content.append(f"- **ID:** {conversation_data['id']}")
        markdown_content.append(f"- **Status:** {conversation_data['status']}")
        if conversation_data['created_at']:
            created_date = datetime.fromisoformat(conversation_data['created_at'].replace('Z', '+00:00'))
            markdown_content.append(f"- **Created:** {created_date.strftime('%Y-%m-%d %H:%M:%S UTC')}")
        if conversation_data['token_count']:
            markdown_content.append(f"- **Total Tokens:** {conversation_data['token_count']}")
        if conversation_data['cost']:
            markdown_content.append(f"- **Total Cost:** ${conversation_data['cost']:.4f}")
        markdown_content.append("")

        # Team information
        if conversation_data['team']:
            team = conversation_data['team']
            markdown_content.append("## Team Configuration")
            markdown_content.append("")
            markdown_content.append(f"**Team:** {team['name']}")
            if team['description']:
                markdown_content.append(f"*{team['description']}*")
            markdown_content.append("")
            
            if team['agents']:
                markdown_content.append("### Agents")
                markdown_content.append("")
                for agent in team['agents']:
                    markdown_content.append(f"- **{agent['role'].title()}** ({agent['model']})")
                    markdown_content.append(f"  - Temperature: {agent['temperature']}")
                    markdown_content.append(f"  - Max Tokens: {agent['max_tokens']}")
                    if agent['system_prompt']:
                        markdown_content.append(f"  - System Prompt: {agent['system_prompt'][:100]}...")
                markdown_content.append("")

        # User message
        if conversation_data['user_message']:
            markdown_content.append("## User Request")
            markdown_content.append("")
            markdown_content.append(conversation_data['user_message'])
            markdown_content.append("")

        # Messages/Conversation Flow
        if conversation_data['messages']:
            markdown_content.append("## Conversation Flow")
            markdown_content.append("")
            
            for i, message in enumerate(conversation_data['messages'], 1):
                if message['message_type'] == 'user_message':
                    markdown_content.append(f"### {i}. User")
                elif message['agent_name']:
                    markdown_content.append(f"### {i}. {message['agent_name']}")
                else:
                    markdown_content.append(f"### {i}. {message['message_type'].replace('_', ' ').title()}")
                
                markdown_content.append("")
                markdown_content.append(message['content'])
                markdown_content.append("")
                
                # Add metadata if available
                if message['token_count'] or message['cost']:
                    metadata_items = []
                    if message['token_count']:
                        metadata_items.append(f"Tokens: {message['token_count']}")
                    if message['cost']:
                        metadata_items.append(f"Cost: ${message['cost']:.4f}")
                    markdown_content.append(f"*{' | '.join(metadata_items)}*")
                    markdown_content.append("")

        # Final response
        if conversation_data['final_response']:
            markdown_content.append("## Final Response")
            markdown_content.append("")
            markdown_content.append(conversation_data['final_response'])
            markdown_content.append("")

        # Footer
        markdown_content.append("---")
        markdown_content.append(f"*Exported on {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')} from AI Collaboration Platform*")

        return "\n".join(markdown_content)

    async def export_to_text(self, conversation_id: int) -> Optional[str]:
        """Export conversation to plain text format."""
        conversation_data = await self.get_conversation_with_details(conversation_id)
        if not conversation_data:
            return None

        text_content = []

        # Header
        text_content.append("=" * 80)
        text_content.append(f"CONVERSATION: {conversation_data['title']}")
        text_content.append("=" * 80)
        text_content.append("")

        # Metadata
        text_content.append(f"ID: {conversation_data['id']}")
        text_content.append(f"Status: {conversation_data['status']}")
        if conversation_data['created_at']:
            created_date = datetime.fromisoformat(conversation_data['created_at'].replace('Z', '+00:00'))
            text_content.append(f"Created: {created_date.strftime('%Y-%m-%d %H:%M:%S UTC')}")
        if conversation_data['token_count']:
            text_content.append(f"Total Tokens: {conversation_data['token_count']}")
        if conversation_data['cost']:
            text_content.append(f"Total Cost: ${conversation_data['cost']:.4f}")
        text_content.append("")

        # Team information
        if conversation_data['team']:
            team = conversation_data['team']
            text_content.append("-" * 40)
            text_content.append("TEAM CONFIGURATION")
            text_content.append("-" * 40)
            text_content.append(f"Team: {team['name']}")
            if team['description']:
                text_content.append(f"Description: {team['description']}")
            text_content.append("")
            
            if team['agents']:
                text_content.append("Agents:")
                for agent in team['agents']:
                    text_content.append(f"  - {agent['role'].title()} ({agent['model']})")
                    text_content.append(f"    Temperature: {agent['temperature']}, Max Tokens: {agent['max_tokens']}")
                text_content.append("")

        # User message
        if conversation_data['user_message']:
            text_content.append("-" * 40)
            text_content.append("USER REQUEST")
            text_content.append("-" * 40)
            text_content.append(conversation_data['user_message'])
            text_content.append("")

        # Messages
        if conversation_data['messages']:
            text_content.append("-" * 40)
            text_content.append("CONVERSATION FLOW")
            text_content.append("-" * 40)
            text_content.append("")
            
            for i, message in enumerate(conversation_data['messages'], 1):
                if message['message_type'] == 'user_message':
                    speaker = "User"
                elif message['agent_name']:
                    speaker = message['agent_name']
                else:
                    speaker = message['message_type'].replace('_', ' ').title()
                
                text_content.append(f"[{i}] {speaker}:")
                text_content.append("")
                
                # Format content with proper indentation
                content_lines = message['content'].split('\n')
                for line in content_lines:
                    text_content.append(f"    {line}")
                text_content.append("")
                
                # Add metadata
                if message['token_count'] or message['cost']:
                    metadata_items = []
                    if message['token_count']:
                        metadata_items.append(f"Tokens: {message['token_count']}")
                    if message['cost']:
                        metadata_items.append(f"Cost: ${message['cost']:.4f}")
                    text_content.append(f"    [{' | '.join(metadata_items)}]")
                    text_content.append("")

        # Final response
        if conversation_data['final_response']:
            text_content.append("-" * 40)
            text_content.append("FINAL RESPONSE")
            text_content.append("-" * 40)
            final_lines = conversation_data['final_response'].split('\n')
            for line in final_lines:
                text_content.append(line)
            text_content.append("")

        # Footer
        text_content.append("=" * 80)
        text_content.append(f"Exported on {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}")
        text_content.append("AI Collaboration Platform")
        text_content.append("=" * 80)

        return "\n".join(text_content)

    async def get_export_summary(self, conversation_id: int) -> Optional[Dict[str, Any]]:
        """Get a summary of what would be exported."""
        conversation_data = await self.get_conversation_with_details(conversation_id)
        if not conversation_data:
            return None

        return {
            "conversation_id": conversation_id,
            "title": conversation_data['title'],
            "message_count": len(conversation_data['messages']),
            "has_team": conversation_data['team'] is not None,
            "team_name": conversation_data['team']['name'] if conversation_data['team'] else None,
            "agent_count": len(conversation_data['team']['agents']) if conversation_data['team'] else 0,
            "total_tokens": conversation_data['token_count'],
            "total_cost": conversation_data['cost'],
            "created_at": conversation_data['created_at'],
            "formats_available": ["json", "markdown", "text"]
        }