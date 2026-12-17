
class ConversationMemory:

    def __init__(self):
        # Existing product-search memory
        self.last_question = None
        self.last_intent = None
        self.last_mcp_result = None
        self.last_products = []

        # Preserve original search requirements
        self.original_budget = None
        self.min_ram_gb = None
        self.original_search_question = None

        # General conversation memory
        self.messages = []

        # Maximum 20 messages (10 exchanges)
        self.max_messages = 20

    def save_search(
        self,
        question,
        mcp_result,
        budget=None,
        min_ram_gb=None
    ):
        self.last_question = question
        self.last_intent = "search_laptops"
        self.last_mcp_result = mcp_result

        self.last_products = mcp_result.get(
            "products", []
        )

        # Store the original requirements only once.
        # Follow-up searches should not overwrite them.
        if self.original_search_question is None:
            self.original_search_question = question

        if budget is not None and self.original_budget is None:
            self.original_budget = budget

        if min_ram_gb is not None and self.min_ram_gb is None:
            self.min_ram_gb = min_ram_gb

    def save_message(self, role, content):
        """
        Save a normal conversation message.
        role can be 'user' or 'assistant'.
        """

        if role not in ["user", "assistant"]:
            return

        if not content:
            return

        self.messages.append({
            "role": role,
            "content": str(content)
        })

        self.messages = self.messages[-self.max_messages:]

    def get_messages(self):
        return self.messages.copy()

    def get_context(self):
        return {
            "last_question": self.last_question,
            "last_intent": self.last_intent,
            "last_mcp_result": self.last_mcp_result,
            "last_products": self.last_products,

            "original_budget": self.original_budget,
            "min_ram_gb": self.min_ram_gb,
            "original_search_question": self.original_search_question,

            "messages": self.messages
        }

    def load_context(self, context):
        if not context:
            self.clear()
            return

        self.last_question = context.get("last_question")
        self.last_intent = context.get("last_intent")
        self.last_mcp_result = context.get("last_mcp_result")
        self.last_products = context.get("last_products", [])

        self.original_budget = context.get("original_budget")
        self.min_ram_gb = context.get("min_ram_gb")
        self.original_search_question = context.get(
            "original_search_question"
        )

        self.messages = context.get("messages", [])[
            -self.max_messages:
        ]

    def clear(self):
        self.last_question = None
        self.last_intent = None
        self.last_mcp_result = None
        self.last_products = []

        self.original_budget = None
        self.min_ram_gb = None
        self.original_search_question = None

        self.messages = []


conversation_memory = ConversationMemory()
