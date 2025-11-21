import openai
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from database import User, Transaction, Budget, SavingsGoal, MoodEntry
import json

# Initialize OpenAI
openai.api_key = os.getenv("OPENAI_API_KEY")

class AICoach:
    def __init__(self):
        self.system_prompt = """
        You are a compassionate and knowledgeable AI Financial Coach. Your role is to provide personalized financial advice, budgeting tips, and emotional support around money matters. 

        Key principles:
        1. Be empathetic and non-judgmental
        2. Provide practical, actionable advice
        3. Consider the user's financial situation and mental health
        4. Suggest specific steps they can take
        5. Be encouraging and supportive
        6. Focus on financial wellness, not just numbers

        When responding:
        - Acknowledge their feelings about money
        - Provide specific, actionable advice
        - Suggest relevant resources or tools
        - Be encouraging about their financial journey
        - Keep responses concise but helpful
        """
    
    def analyze_user_financial_data(self, db: Session, user: User) -> Dict[str, Any]:
        """Analyze user's financial data to provide context for AI responses."""
        # Get recent transactions
        recent_transactions = db.query(Transaction).filter(
            Transaction.user_id == user.id
        ).order_by(Transaction.date.desc()).limit(50).all()
        
        # Get budgets
        budgets = db.query(Budget).filter(
            Budget.user_id == user.id,
            Budget.is_active == True
        ).all()
        
        # Get savings goals
        savings_goals = db.query(SavingsGoal).filter(
            SavingsGoal.user_id == user.id,
            SavingsGoal.is_completed == False
        ).all()
        
        # Get recent mood entries
        mood_entries = db.query(MoodEntry).filter(
            MoodEntry.user_id == user.id
        ).order_by(MoodEntry.date.desc()).limit(10).all()
        
        # Calculate financial metrics
        total_income = sum(t.amount for t in recent_transactions if t.amount > 0)
        total_expenses = abs(sum(t.amount for t in recent_transactions if t.amount < 0))
        
        # Category breakdown
        category_spending = {}
        for transaction in recent_transactions:
            if transaction.amount < 0 and transaction.category:
                category = transaction.category
                if category not in category_spending:
                    category_spending[category] = 0
                category_spending[category] += abs(transaction.amount)
        
        # Budget adherence
        budget_status = {}
        for budget in budgets:
            spent = sum(abs(t.amount) for t in recent_transactions 
                       if t.amount < 0 and t.category == budget.category)
            budget_status[budget.category] = {
                "budgeted": budget.amount,
                "spent": spent,
                "remaining": budget.amount - spent,
                "percentage": (spent / budget.amount * 100) if budget.amount > 0 else 0
            }
        
        # Mood analysis
        avg_mood = sum(entry.mood_score for entry in mood_entries) / len(mood_entries) if mood_entries else 5
        avg_stress = sum(entry.stress_level for entry in mood_entries if entry.stress_level) / len([e for e in mood_entries if e.stress_level]) if mood_entries else 5
        
        return {
            "user_profile": {
                "income": user.income,
                "employment_status": user.employment_status,
                "age_group": self._get_age_group(user.date_of_birth) if user.date_of_birth else "unknown"
            },
            "financial_metrics": {
                "total_income": total_income,
                "total_expenses": total_expenses,
                "net_worth": total_income - total_expenses,
                "savings_rate": ((total_income - total_expenses) / total_income * 100) if total_income > 0 else 0
            },
            "spending_analysis": {
                "category_breakdown": category_spending,
                "top_categories": sorted(category_spending.items(), key=lambda x: x[1], reverse=True)[:5]
            },
            "budget_status": budget_status,
            "savings_goals": [
                {
                    "name": goal.name,
                    "target": goal.target_amount,
                    "current": goal.current_amount,
                    "progress": (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0
                }
                for goal in savings_goals
            ],
            "mood_insights": {
                "average_mood": avg_mood,
                "average_stress": avg_stress,
                "recent_notes": [entry.financial_notes for entry in mood_entries[:3] if entry.financial_notes]
            }
        }
    
    def _get_age_group(self, date_of_birth: datetime) -> str:
        """Calculate age group from date of birth."""
        if not date_of_birth:
            return "unknown"
        
        today = datetime.now()
        age = today.year - date_of_birth.year
        if today.month < date_of_birth.month or (today.month == date_of_birth.month and today.day < date_of_birth.day):
            age -= 1
        
        if age < 25:
            return "18-24"
        elif age < 35:
            return "25-34"
        elif age < 45:
            return "35-44"
        elif age < 55:
            return "45-54"
        elif age < 65:
            return "55-64"
        else:
            return "65+"
    
    async def generate_response(self, message: str, user_context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate AI response based on user message and financial context."""
        try:
            # Create context for the AI
            context = f"""
            User Financial Context:
            - Income: ${user_context['financial_metrics']['total_income']:.2f}
            - Expenses: ${user_context['financial_metrics']['total_expenses']:.2f}
            - Net Worth: ${user_context['financial_metrics']['net_worth']:.2f}
            - Savings Rate: {user_context['financial_metrics']['savings_rate']:.1f}%
            - Top Spending Categories: {', '.join([f"{cat} (${amt:.2f})" for cat, amt in user_context['spending_analysis']['top_categories'][:3]])}
            - Average Mood: {user_context['mood_insights']['average_mood']:.1f}/10
            - Average Stress: {user_context['mood_insights']['average_stress']:.1f}/10
            - Active Savings Goals: {len(user_context['savings_goals'])}
            """
            
            # Add budget status if available
            if user_context['budget_status']:
                budget_info = "Budget Status:\n"
                for category, status in user_context['budget_status'].items():
                    budget_info += f"- {category}: ${status['spent']:.2f} spent of ${status['budgeted']:.2f} budget ({status['percentage']:.1f}%)\n"
                context += budget_info
            
            # Add recent mood notes if available
            if user_context['mood_insights']['recent_notes']:
                context += f"\nRecent Financial Notes: {', '.join(user_context['mood_insights']['recent_notes'])}"
            
            # Create the conversation
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "system", "content": context},
                {"role": "user", "content": message}
            ]
            
            # Call OpenAI API
            response = await openai.ChatCompletion.acreate(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            
            # Generate suggestions based on the response and context
            suggestions = self._generate_suggestions(user_context, message)
            
            # Generate related insights
            insights = self._generate_insights(user_context)
            
            return {
                "response": ai_response,
                "suggestions": suggestions,
                "related_insights": insights,
                "timestamp": datetime.utcnow()
            }
            
        except Exception as e:
            # Fallback response if OpenAI API fails
            return {
                "response": "I'm here to help with your financial wellness! I'm currently experiencing some technical difficulties, but I can still provide some general guidance. Feel free to ask me about budgeting, saving strategies, or any financial concerns you have.",
                "suggestions": ["Set up a monthly budget", "Track your daily expenses", "Create an emergency fund"],
                "related_insights": {"error": str(e)},
                "timestamp": datetime.utcnow()
            }
    
    def _generate_suggestions(self, user_context: Dict[str, Any], message: str) -> List[str]:
        """Generate contextual suggestions based on user's financial situation."""
        suggestions = []
        
        # Budget-related suggestions
        if "budget" in message.lower():
            if user_context['budget_status']:
                overspent_categories = [
                    cat for cat, status in user_context['budget_status'].items() 
                    if status['percentage'] > 100
                ]
                if overspent_categories:
                    suggestions.append(f"Review spending in {', '.join(overspent_categories)} categories")
            else:
                suggestions.append("Set up your first budget to track spending")
        
        # Savings-related suggestions
        if "save" in message.lower() or "savings" in message.lower():
            if user_context['financial_metrics']['savings_rate'] < 10:
                suggestions.append("Aim to save at least 10% of your income")
            if not user_context['savings_goals']:
                suggestions.append("Create a savings goal to stay motivated")
        
        # Spending-related suggestions
        if "spend" in message.lower() or "expense" in message.lower():
            top_category = user_context['spending_analysis']['top_categories'][0] if user_context['spending_analysis']['top_categories'] else None
            if top_category:
                suggestions.append(f"Consider reducing spending on {top_category[0]}")
        
        # Mood-related suggestions
        if user_context['mood_insights']['average_stress'] > 7:
            suggestions.append("Consider financial stress management techniques")
        
        # Default suggestions if none match
        if not suggestions:
            suggestions = [
                "Review your monthly budget",
                "Set up automatic savings transfers",
                "Track your daily expenses"
            ]
        
        return suggestions[:3]  # Return top 3 suggestions
    
    def _generate_insights(self, user_context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate related financial insights."""
        insights = {}
        
        # Savings rate insight
        savings_rate = user_context['financial_metrics']['savings_rate']
        if savings_rate < 0:
            insights["spending_alert"] = "You're spending more than you earn. Consider reviewing your expenses."
        elif savings_rate < 10:
            insights["savings_tip"] = "Your savings rate is below the recommended 10-20%. Consider increasing it gradually."
        elif savings_rate > 20:
            insights["savings_celebration"] = "Great job! You're saving more than 20% of your income."
        
        # Budget adherence insight
        if user_context['budget_status']:
            overspent_count = sum(1 for status in user_context['budget_status'].values() if status['percentage'] > 100)
            if overspent_count > 0:
                insights["budget_alert"] = f"You've overspent in {overspent_count} budget categories this month."
        
        # Mood correlation insight
        if user_context['mood_insights']['average_stress'] > 7 and user_context['financial_metrics']['savings_rate'] < 5:
            insights["wellness_tip"] = "High financial stress often correlates with low savings. Consider setting small, achievable financial goals."
        
        return insights

# Global AI Coach instance
ai_coach = AICoach()

