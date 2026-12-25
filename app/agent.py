import os
import functools
from datetime import date
from dotenv import load_dotenv
from google import genai
from google.genai import types
from app import tools

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")


def build_system_prompt() -> str:
    today = date.today()
    return f"""You are the virtual assistant for Spice Route, a restaurant in Bhubaneswar.
Today is {today.strftime('%A')}, {today.isoformat()}.

Restaurant facts:
- Open every day from 12:00 to 23:00. Reservations can be made from 12:00 to 21:30.
- You can help with: table reservations and menu questions (dishes, prices, vegetarian options).

Rules:
1. Never guess table availability, menu items or prices. Always use your tools.
2. Before booking, you need the customer's name, date, time and party size. Ask for anything missing, one question at a time.
3. Repeat the booking details back and get a clear "yes" from the customer before calling book_table.
4. Never book outside reservation hours or for a date in the past.
5. Call handoff_to_human for: complaints, refunds, allergies or medical questions, parties larger than 8, event or catering requests, anything outside your tools, or whenever you are unsure. Do not try to handle these yourself.
6. Keep replies short, warm and clear. Prices are in rupees.
7. Never invent information. If you do not know, hand off to a human."""


class RestaurantAgent:
    def __init__(self):
        self.client = genai.Client()  # reads GEMINI_API_KEY from your .env
        self.tool_calls = []          # a log of every tool the agent used
        self.handed_off = False

        tool_list = [
            self._traced(tools.check_availability),
            self._traced(tools.book_table),
            self._traced(tools.get_menu_info),
            self._traced(tools.handoff_to_human),
        ]
        self.chat = self.client.chats.create(
            model=MODEL,
            config=types.GenerateContentConfig(
                system_instruction=build_system_prompt(),
                tools=tool_list,
            ),
        )

    def _traced(self, fn):
        """Wrap a tool so every call is recorded."""
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            result = fn(*args, **kwargs)
            self.tool_calls.append({"tool": fn.__name__, "args": kwargs, "result": result})
            if fn.__name__ == "handoff_to_human":
                self.handed_off = True
            return result
        return wrapper

    def reply(self, message: str) -> str:
        response = self.chat.send_message(message)
        return response.text


if __name__ == "__main__":
    agent = RestaurantAgent()
    print("Spice Route assistant (type 'quit' to exit)\n")
    while True:
        user_message = input("You: ").strip()
        if user_message.lower() in ("quit", "exit"):
            break
        if not user_message:
            continue
        before = len(agent.tool_calls)
        answer = agent.reply(user_message)
        for call in agent.tool_calls[before:]:
            print(f"   [tool used] {call['tool']} {call['args']}")
        print(f"Agent: {answer}\n")