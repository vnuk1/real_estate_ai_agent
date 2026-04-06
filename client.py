import requests
from rich.markdown import Markdown
from rich.console import Console

console = Console()

while True:
    user_id=input("Введите user_id\n")
    user_input = input("Вы: ")

    response = requests.post(
        "http://localhost:8000/chat",
        json={
            "user_id": user_id,
            "user_message": user_input
        }
    )
    data = response.json()

    markdown = Markdown(data['response'])
    console.print("\nБот: ", end="")
    console.print(markdown)
    print()
