from dataclasses import dataclass, field

from llm.gemini import LLMMessage


@dataclass
class ConversationContext:
    max_messages: int = 12
    messages: list[LLMMessage] = field(default_factory=list)

    def add(self, message: LLMMessage) -> None:
        self.messages.append(message)
        self._trim()

    def add_many(self, messages: list[LLMMessage]) -> None:
        self.messages.extend(messages)
        self._trim()

    def snapshot(self) -> list[LLMMessage]:
        return list(self.messages)

    def _trim(self) -> None:
        if len(self.messages) <= self.max_messages:
            return

        first_message = self.messages[0]
        recent_messages = self.messages[-(self.max_messages - 1) :]
        self.messages = [first_message, *recent_messages]
