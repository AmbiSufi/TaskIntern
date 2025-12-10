"""AI Service module for Groq LLM integration with LangChain"""

import os
from typing import Optional, Dict, Any, List
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.memory import ConversationBufferMemory


class GroqLocal:
    """
    A class to handle Groq LLM integration with LangChain.

    This class initializes a LangChain LLM client with Groq,
    loads system prompts, and handles queries with conversation memory.
    """

    def __init__(self, system_prompt_path: str = "system_prompt.txt"):
        """
        Initialize the GroqLocal instance.

        Args:
            system_prompt_path: Path to the system prompt text file
        """
        # Get environment variables
        self.model_name = os.getenv("GROQ_MODEL_NAME", "mixtral-8x7b-32768")
        self.api_key = os.getenv("GROQ_API_KEY")

        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")

        # Initialize the LangChain Groq client
        self.llm = ChatGroq(
            groq_api_key=self.api_key,
            model_name=self.model_name,
            temperature=float(os.getenv("TEMPERATURE", "0.7")),
            max_tokens=int(os.getenv("MAX_TOKENS", "2048"))
        )

        # Load system prompt
        self.system_prompt = self._load_system_prompt(system_prompt_path)

        # Initialize conversation memory
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )

        # Create prompt template
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}")
        ])

        # Create the conversation chain
        self.conversation_chain = self.prompt_template | self.llm

    def _load_system_prompt(self, file_path: str) -> str:
        """
        Load system prompt from a text file.

        Args:
            file_path: Path to the system prompt file

        Returns:
            System prompt text
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except FileNotFoundError:
            default_prompt = "You are a helpful AI assistant powered by Groq."
            print(f"Warning: {file_path} not found. Using default prompt.")
            return default_prompt

    def query(self, message: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Send a query to the LLM and get a response.

        Args:
            message: The user's message/query
            context: Optional context dictionary for the query

        Returns:
            The AI's response as a string
        """
        try:
            # Get chat history from memory
            chat_history = self.memory.chat_memory.messages

            # Prepare the input
            input_data = {
                "chat_history": chat_history,
                "input": message
            }

            # If context is provided, add it to the message
            if context:
                context_str = "\n".join([f"{k}: {v}" for k, v in context.items()])
                input_data["input"] = f"Context:\n{context_str}\n\nUser Message: {message}"

            # Get response from the LLM
            response = self.conversation_chain.invoke(input_data)

            # Save the interaction to memory
            self.memory.chat_memory.add_user_message(message)
            self.memory.chat_memory.add_ai_message(response.content)

            return response.content

        except Exception as e:
            error_msg = f"Error querying LLM: {str(e)}"
            print(error_msg)
            return f"I apologize, but I encountered an error: {str(e)}"

    def clear_memory(self):
        """Clear the conversation memory."""
        self.memory.clear()

    def get_conversation_history(self) -> List[Dict[str, str]]:
        """
        Get the conversation history.

        Returns:
            List of message dictionaries with 'role' and 'content' keys
        """
        history = []
        for message in self.memory.chat_memory.messages:
            if isinstance(message, HumanMessage):
                history.append({"role": "user", "content": message.content})
            elif isinstance(message, AIMessage):
                history.append({"role": "assistant", "content": message.content})
        return history

    def set_system_prompt(self, new_prompt: str):
        """
        Update the system prompt.

        Args:
            new_prompt: New system prompt text
        """
        self.system_prompt = new_prompt
        # Recreate the prompt template with new system prompt
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}")
        ])
        self.conversation_chain = self.prompt_template | self.llm

    def __repr__(self) -> str:
        """String representation of the GroqLocal instance."""
        return f"GroqLocal(model={self.model_name})"