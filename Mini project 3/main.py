from piggy_tracker import ExpenseTracker,CATEGORIES
while True:
    try:
        budget=float(input("Enter monthly budget:\n>> "))
        if budget<=0:
            print("Budget must be more than zero.")
            continue
        break
    except ValueError:
        print("Please enter a valid number.")
tracker=ExpenseTracker(budget)
while True:
    print("\n===== SAVE THE PIGGY =====")
    print("1. Add expense")
    print("2. Show expenses")
    print("3. Summary")
    print("4. Piggy's mood")
    print("5. My badges")
    print("6. Pie chart")
    print("0. Save and exit")
    choice=input("Enter your choice:\n>> ")
    if choice=='1':
        try:
            amt=float(input("Enter amount:\n>> "))
            cat=input(f"Enter category {CATEGORIES}:\n>> ").strip().capitalize()
            note=input("Enter note:\n>> ")
            tracker.add_expense(amt,cat,note)
        except ValueError as e:
            print("Error:",e)
    elif choice=='2':
        tracker.show_expenses()
    elif choice=='3':
        total,left,percent=tracker.get_summary()
        print(f"Total spent : {total:g}")
        print(f"Money left  : {left:g}")
        print(f"Budget used : {percent:.0f}%")
    elif choice=='4':
        print(tracker.piggy_mood())
    elif choice=='5':
        print("Badges:",tracker.get_badges())
    elif choice=='6':
        tracker.plot_pie_chart()
    elif choice=='0':
        tracker.save_expenses()
        print("Goodbye!")
        break
    else:
        print("Invalid choice. Please try again.")
