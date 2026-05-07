import datetime

def get_morning_briefing(gmail, memory):
    """
    Full morning briefing — weather, emails,
    WhatsApp summary, memory, tasks
    """
    now   = datetime.datetime.now()
    hour  = now.hour
    day   = now.strftime("%A, %B %d")

    # Greeting based on time
    if hour < 12:
        greeting = "Good morning"
    elif hour < 17:
        greeting = "Good afternoon"
    else:
        greeting = "Good evening"

    briefing = f"{greeting}, Lokesh. Today is {day}. "

    # Unread emails
    try:
        count_result = gmail.get_unread_count()
        # Extract number from result string
        import re
        nums = re.findall(r'\d+', count_result)
        if nums:
            count = nums[0]
            if int(count) > 0:
                briefing += f"You have {count} unread emails. "
            else:
                briefing += "Your inbox is clear. "
    except:
        pass

    # Memory facts
    try:
        facts = memory.get_all_facts()
        if facts:
            recent_facts = facts[-3:]
            briefing += "From our last conversations: "
            for fact, cat in recent_facts:
                # Clean fact text
                clean = fact.replace("Lokesh said:", "").strip()
                if len(clean) > 10:
                    briefing += f"{clean}. "
    except:
        pass

    # Recent memory turns
    try:
        stats = memory.memory_stats()
        turns = stats['conversation_turns']
        briefing += f"I have {turns} conversations in memory. "
    except:
        pass

    briefing += "What would you like to work on today?"

    return briefing