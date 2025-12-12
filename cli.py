# cli.py
from bot.engine import respond, SessionState

print("Chatbot başlatıldı. Çıkmak için 'q' yazın.\n")

state = SessionState()

while True:
    user = input("Siz: ")
    if user.lower() == "q":
        print("Chatbot: Görüşmek üzere!")
        break

    result = respond(user, state)
    print("Chatbot:", result["reply"])
    #print("[DEBUG]", result)
