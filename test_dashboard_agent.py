from aiagent_dashboard import dashboard_agent


questions = [
    "How many tasks are there?",
    "How many pending tasks?",
    "How many completed tasks?",
    "How many contacts?",
    "Show pending tasks",
    "Show today's completed tasks",
    "Which contacts were not found?",
    "How many calls today?"
    "How many tasks are there?"
]


for question in questions:
    print("\nQUESTION:", question)

    answer = dashboard_agent(question)

    print("ANSWER:")
    print(answer)