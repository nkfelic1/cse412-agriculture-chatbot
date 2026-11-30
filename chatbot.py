from geminiClient import GeminiClient
from tools import ensure_request_allowed


def main():
    client = GeminiClient()

    print('Welcome to Agri! Type in queries related to agriculture. Type "quit" to exit.')

    while True:
        user_input = input('User: ')
        if not ensure_request_allowed(user_input):
            print('Agri: Sorry, I can only answer read-only questions about agriculture data. Please ask a different question.')
            continue
        command = user_input.strip().lower().split()

        if not command:
            continue
        if command[0] == 'quit':
            break

        reply = client.call_gemini(user_input)
        print('Agri:', reply)

    print('Thank you for chatting with Agri!')


if __name__ == '__main__':
    main()