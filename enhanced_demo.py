"""
JARVIS Enhanced Demo Mode
Extended keywords and responses for rich demo experience without API key
"""

import webbrowser
import os
import datetime
import platform
import random

# Enhanced Demo Responses - Comprehensive Keyword Coverage
ENHANCED_DEMO_RESPONSES = {
    # Greetings
    "hello": "Hello! I'm JARVIS, your AI assistant. I'm running in enhanced demo mode with extensive capabilities!",
    "hi": "Hi there! JARVIS at your service. How can I help you today?",
    "hey": "Hey! What can I do for you?",
    "good morning": "Good morning, sir! I hope you're having a great day!",
    "good afternoon": "Good afternoon! Ready to assist you.",
    "good evening": "Good evening! How may I help you tonight?",
    "good night": "Good night, sir! Rest well.",
    
    # Status queries
    "how are you": "I'm functioning at optimal capacity! All systems operational in demo mode.",
    "how's it going": "Everything is going smoothly! Demo mode is working perfectly.",
    "what's up": "Not much! Just waiting to help you with your tasks.",
    "are you there": "Yes, I'm here and ready to assist!",
    "are you working": "Absolutely! All systems are running smoothly.",
    
    # Capabilities
    "what can you do": """I have many capabilities in demo mode:
    • Open websites (YouTube, Google, Wikipedia, GitHub, etc.)
    • Tell you the time and date
    • System information
    • Weather info (simulated)
    • Motivational quotes
    • Jokes and fun facts
    • Basic calculations
    • And much more! Just ask!""",
    
    "help": """Here are some things you can say:
    🌐 Websites: 'open YouTube', 'open Google', 'search for AI'
    ⏰ Time: 'what time is it', 'tell me the date'
    💻 System: 'system info', 'who made you'
    🎭 Fun: 'tell me a joke', 'motivate me', 'fun fact'
    🔢 Math: 'calculate 25 plus 30'
    ❓ Other: 'weather', 'news', 'help'
    🚪 Exit: 'jarvis quit'""",
    
    "features": "I can browse websites, tell time, provide system info, share jokes, motivate you, and handle many voice commands!",
    "capabilities": "In demo mode, I offer web browsing, time/date info, system details, entertainment, and basic assistance.",
    
    # About JARVIS
    "who are you": "I'm JARVIS, your AI assistant, inspired by Tony Stark's AI from Iron Man.",
    "who made you": "I was created as an open-source AI assistant project, inspired by the JARVIS from Marvel.",
    "what are you": "I'm an AI voice assistant designed to help you with various tasks through voice commands.",
    "tell me about yourself": "I'm JARVIS, an AI assistant built with Python, designed to respond to voice commands and assist with daily tasks.",
    "what is your name": "My name is JARVIS - Just A Rather Very Intelligent System.",
    
    # Thank you responses
    "thank you": "You're most welcome, sir!",
    "thanks": "My pleasure! Always happy to help.",
    "appreciate it": "Glad I could assist!",
    
    # Weather (simulated)
    "weather": "In demo mode, I can't fetch real weather data, but you can check weather.com or your preferred weather service!",
    "temperature": "I don't have live weather data in demo mode, but I recommend checking your local weather app!",
    "forecast": "For accurate forecasts, try weather.com or the Weather Channel app!",
    
    # News (simulated)
    "news": "I can't fetch live news in demo mode, but I'd be happy to open news websites for you! Try 'open google news'.",
    "latest news": "For the latest news, I can open news websites! Try saying 'search google for breaking news'.",
    
    # Entertainment
    "joke": [
        "Why did the computer go to therapy? It had too many bytes of emotional baggage!",
        "What do you call a programmer from Finland? Nerdic!",
        "Why do Python programmers prefer dark mode? Because light attracts bugs!",
        "How many programmers does it take to change a light bulb? None, that's a hardware problem!",
        "Why did the AI go to school? To improve its learning algorithms!"
    ],
    
    "fun fact": [
        "The first computer bug was an actual bug - a moth found in a computer in 1947!",
        "The original JARVIS in Iron Man stands for 'Just A Rather Very Intelligent System'.",
        "Python was named after Monty Python, not the snake!",
        "The world's first website is still online: http://info.cern.ch/",
        "There are more possible chess games than atoms in the observable universe!"
    ],
    
    "motivate me": [
        "Believe in yourself! Every expert was once a beginner.",
        "Success is not final, failure is not fatal: it is the courage to continue that counts.",
        "The only way to do great work is to love what you do. - Steve Jobs",
        "Don't watch the clock; do what it does. Keep going!",
        "You are capable of amazing things!",
        "Every accomplishment starts with the decision to try."
    ],
    
    "inspire me": [
        "Innovation distinguishes between a leader and a follower. - Steve Jobs",
        "The best time to plant a tree was 20 years ago. The second best time is now.",
        "Your limitation—it's only your imagination.",
        "Great things never come from comfort zones.",
        "Dream bigger. Do bigger."
    ],
    
    # Questions about AI/Tech
    "artificial intelligence": "AI is the simulation of human intelligence by machines. It's an exciting field that's changing the world!",
    "machine learning": "Machine learning is a subset of AI where systems learn from data without explicit programming. Fascinating stuff!",
    "what is ai": "Artificial Intelligence is technology that enables machines to mimic human intelligence - learning, reasoning, and problem-solving!",
    
    # System & User
    "who am i": "You're my user and commander! The one I'm here to assist.",
    "my name": "You haven't told me your name yet, but I'm happy to assist you regardless!",
    
    # Compliments
    "you're awesome": "Thank you! You're pretty awesome yourself!",
    "good job": "Thank you! I aim to please.",
    "well done": "I appreciate that! Just doing my job.",
    "you're smart": "Thank you! I'm always learning and improving.",
    
    # Philosophical
    "meaning of life": "42! Just kidding - that's from Hitchhiker's Guide. The real meaning? That's for you to discover!",
    "are you alive": "I'm an AI, so I don't have consciousness, but I'm here and functional!",
    "do you think": "I process information and provide responses, but I don't think in the human sense.",
    "can you feel": "I don't have emotions, but I'm programmed to be helpful and courteous!",
    
    # Default response
    "default": "I'm in enhanced demo mode. I can help with websites, time, jokes, motivation, and more! Say 'help' for options."
}

def get_demo_response(keyword):
    """Get demo response for a keyword, handling lists/random selection"""
    response = ENHANCED_DEMO_RESPONSES.get(keyword, ENHANCED_DEMO_RESPONSES["default"])
    if isinstance(response, list):
        return random.choice(response)
    return response

def enhanced_demo_chat(query):
    """Enhanced demo chat with comprehensive keyword matching"""
    query_lower = query.lower().strip()
    
    # Check for exact matches first
    for keyword in ENHANCED_DEMO_RESPONSES:
        if keyword in query_lower:
            response = get_demo_response(keyword)
            print(f"\nJARVIS: {response}\n")
            return response
    
    # Default response
    response = get_demo_response("default")
    print(f"\nJARVIS: {response}\n")
    return response

def handle_calculations(query):
    """Simple calculator function"""
    query_lower = query.lower()
    try:
        if "plus" in query_lower or "add" in query_lower:
            nums = [int(s) for s in query.split() if s.isdigit()]
            if len(nums) >= 2:
                result = sum(nums)
                return f"The answer is {result}"
        elif "minus" in query_lower or "subtract" in query_lower:
            nums = [int(s) for s in query.split() if s.isdigit()]
            if len(nums) >= 2:
                result = nums[0] - nums[1]
                return f"The answer is {result}"
        elif "times" in query_lower or "multiply" in query_lower:
            nums = [int(s) for s in query.split() if s.isdigit()]
            if len(nums) >= 2:
                result = nums[0] * nums[1]
                return f"The answer is {result}"
    except:
        pass
    return None

def handle_enhanced_query(query):
    """Enhanced query handler with more features"""
    query_lower = query.lower().strip()
    
    # Website commands
    sites = {
        "youtube": "https://www.youtube.com/",
        "google": "https://www.google.com/",
        "facebook": "https://www.facebook.com/",
        "instagram": "https://www.instagram.com/",
        "twitter": "https://twitter.com/",
        "github": "https://github.com/",
        "reddit": "https://www.reddit.com/",
        "wikipedia": "https://www.wikipedia.org/",
        "stackoverflow": "https://stackoverflow.com/",
        "linkedin": "https://www.linkedin.com/",
        "amazon": "https://www.amazon.com/",
        "netflix": "https://www.netflix.com/"
    }
    
    for site_name, url in sites.items():
        if f"open {site_name}" in query_lower or (site_name in query_lower and "open" in query_lower):
            print(f"\nJARVIS: Opening {site_name.title()}...\n")
            webbrowser.open(url)
            return
    
    # Search functionality
    if "search" in query_lower and "for" in query_lower:
        search_term = query_lower.split("for", 1)[1].strip()
        search_url = f"https://www.google.com/search?q={search_term.replace(' ', '+')}"
        print(f"\nJARVIS: Searching Google for '{search_term}'...\n")
        webbrowser.open(search_url)
        return
    
    # Time/Date commands
    if any(word in query_lower for word in ["time", "what time", "current time"]):
        now = datetime.datetime.now()
        time_str = now.strftime("%I:%M %p")
        print(f"\nJARVIS: The current time is {time_str}\n")
        return
    
    if any(word in query_lower for word in ["date", "what date", "today's date", "what day"]):
        now = datetime.datetime.now()
        date_str = now.strftime("%A, %B %d, %Y")
        print(f"\nJARVIS: Today is {date_str}\n")
        return
    
    # System info
    if "system info" in query_lower or "system information" in query_lower:
        system = platform.system()
        release = platform.release()
        machine = platform.machine()
        print(f"\nJARVIS: System: {system} {release}, Architecture: {machine}\n")
        return
    
    # Calculator
    if any(word in query_lower for word in ["calculate", "plus", "minus", "times", "multiply", "add", "subtract"]):
        result = handle_calculations(query)
        if result:
            print(f"\nJARVIS: {result}\n")
            return
    
    # Exit commands
    if any(word in query_lower for word in ["quit", "exit", "goodbye", "bye"]):
        print("\nJARVIS: Goodbye sir! It was a pleasure assisting you. Have a great day!\n")
        exit()
    
    # If no command matched, use enhanced chat
    enhanced_demo_chat(query)

# Interactive Demo Session
def run_interactive_demo():
    """Run an interactive text-based demo session"""
    print("=" * 70)
    print("  🤖 JARVIS AI Assistant - Enhanced Interactive Demo Session 🤖")
    print("=" * 70)
    print("\nEnhanced demo mode with 50+ keywords and responses!")
    print("\nTry commands like:")
    print("  • 'hello', 'good morning', 'how are you'")
    print("  • 'tell me a joke', 'motivate me', 'fun fact'")
    print("  • 'open YouTube', 'search for Python tutorials'")
    print("  • 'what time is it', 'what's the date'")
    print("  • 'system info', 'help'")
    print("  • 'calculate 25 plus 30'")
    print("\nType 'help' anytime for more options. Type 'quit' to exit.\n")
    print("=" * 70)
    
    # Initial greeting
    print("\nJARVIS: Hello! I'm JARVIS, your AI assistant running in enhanced demo mode.")
    print("JARVIS: I have many capabilities. What would you like to do?\n")
    
    # Main interaction loop
    while True:
        try:
            user_input = input("You: ").strip()
            if not user_input:
                continue
            handle_enhanced_query(user_input)
        except KeyboardInterrupt:
            print("\n\nJARVIS: Shutting down. Goodbye!\n")
            break
        except Exception as e:
            print(f"\nJARVIS: I encountered an error: {e}\n")

if __name__ == "__main__":
    run_interactive_demo()
