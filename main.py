from graph import app

if __name__ == "__main__":
    
    while True: 
        message = input("You: ")

        if message.lower() in ["exit", "quit", "q"]:
            break
        
        print()

        final_state = None

        for event in app.stream({"message": message}, stream_mode="updates"):
            # print(event['answer'])
            for _, update in event.items(): 
                final_state = {**(final_state or {}), **update}
            
        print(f"AI: {final_state['answer']}")

        print()
        


