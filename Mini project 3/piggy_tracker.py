import os
from datetime import date
import pandas as pd
import matplotlib.pyplot as plt
CATEGORIES=('Food','Travel','Study','Fun','Other')
class ExpenseTracker:
    def __init__(self,budget,filename='expenses.csv'):
        self.budget=budget
        self.filename=filename
        self.expenses=[]
        self.load_expenses()
    def load_expenses(self):
        try:
            if os.path.exists(self.filename):
                df=pd.read_csv(self.filename)
                self.expenses=df.to_dict('records')
        except Exception as e:
            print(f"Error loading file:{e}")
    def save_expenses(self):
        df=pd.DataFrame(self.expenses,columns=['Date','Amount','Category','Note'])
        df.to_csv(self.filename,index=False)
        print("Expenses saved to",self.filename)
    def add_expense(self,amount,category,note):
        if amount<=0:
            raise ValueError("Amount must be greater than zero.")
        if category not in CATEGORIES:
            raise ValueError(f"Invalid category. Choose from {CATEGORIES}")
        expense={'Date':str(date.today()),'Amount':amount,'Category':category,'Note':note}
        self.expenses.append(expense)
        print("Expense added.")
    def show_expenses(self):
        if not self.expenses:
            print("No expenses recorded yet.")
            return
        df=pd.DataFrame(self.expenses)
        print(df.to_string(index=False))
    def get_summary(self):
        total=sum(item['Amount'] for item in self.expenses)
        left=self.budget-total
        percent=(total/self.budget)*100
        return total,left,percent
    def piggy_mood(self):
        _,_,percent=self.get_summary()
        if percent<50:
            return "Piggy is Happy: Great going!"
        elif percent<80:
            return "Piggy is Okay: Keep an eye on it."
        elif percent<=100:
            return "Piggy is Worried: Slow down!"
        else:
            return "Piggy is Broke: Piggy is empty!"
    def get_badges(self):
        badges=[]
        count=len(self.expenses)
        _,_,percent=self.get_summary()
        if count>=1:
            badges.append("First Step")
        if count>=10:
            badges.append("Record Keeper")
        if count>=10 and percent<80:
            badges.append("Smart Saver")
        return ", ".join(badges) if badges else "No badges yet"
    def plot_pie_chart(self):
        if not self.expenses:
            print("No expenses to plot.")
            return
        df=pd.DataFrame(self.expenses)
        cat_sum=df.groupby('Category')['Amount'].sum()
        plt.figure(figsize=(6,6))
        plt.pie(cat_sum,labels=cat_sum.index,autopct='%1.1f%%',startangle=90)
        plt.title('Spending by Category')
        plt.show()
