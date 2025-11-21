# Financial Wellness+ App

A comprehensive personal finance management application with AI-powered coaching, local cost-of-living insights, government program matching, and mental health analytics.

## 🚀 Features

### Core Features
- **AI Financial Coach**: Personalized budgeting advice and financial tips
- **Unified Dashboard**: Complete financial overview with spending analytics
- **Savings Automation**: Smart recommendations for savings goals
- **Local Cost-of-Living Insights**: Neighborhood-specific spending data and trends
- **Government Program Matching**: Automated eligibility checking for assistance programs
- **Mental Health Analytics**: Mood tracking with financial wellness correlation

### Technical Features
- **Modern Stack**: FastAPI + Next.js + TypeScript + TailwindCSS
- **AI Integration**: OpenAI GPT for financial coaching
- **Secure Authentication**: JWT-based auth with NextAuth.js
- **Database**: SQLAlchemy with PostgreSQL/SQLite support
- **Real-time Chat**: AI coach with contextual financial advice

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - Database ORM
- **PostgreSQL/SQLite** - Database
- **OpenAI API** - AI financial coaching
- **JWT** - Authentication tokens
- **Pydantic** - Data validation

### Frontend
- **Next.js 15** - React framework with App Router
- **TypeScript** - Type safety
- **TailwindCSS** - Utility-first CSS
- **NextAuth.js** - Authentication
- **Heroicons** - Icon library

## 📋 Prerequisites

- Python 3.9+
- Node.js 18+
- npm or yarn
- OpenAI API key (for AI features)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd fastapi-finance-app
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp env_example.txt .env
# Edit .env with your configuration

# Run the backend server
python main.py
```

The backend will be available at `http://localhost:8000`

### 3. Frontend Setup

```bash
# Navigate to frontend directory (in a new terminal)
cd frontend

# Install dependencies
npm install

# Run the development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
# Database
DATABASE_URL=sqlite:///./finance_app.db

# JWT
SECRET_KEY=your-super-secret-key-change-this-in-production

# OpenAI (for AI Coach)
OPENAI_API_KEY=your-openai-api-key-here

# External APIs (optional)
PLAID_CLIENT_ID=your-plaid-client-id
PLAID_SECRET=your-plaid-secret
PLAID_ENVIRONMENT=sandbox
```

### Database Setup

The app uses SQLite by default for development. For production, update `DATABASE_URL` to use PostgreSQL:

```env
DATABASE_URL=postgresql://username:password@localhost/finance_app
```

## 📱 Usage

### 1. User Registration
- Visit `http://localhost:3000/signup`
- Create an account with email and password

### 2. Dashboard
- View financial overview, budgets, and savings goals
- Track spending patterns and net worth

### 3. AI Financial Coach
- Chat with AI for personalized financial advice
- Get suggestions based on your financial data
- Receive insights and recommendations

### 4. Mood Tracking
- Optional mood check-ins for financial wellness
- Private analytics on financial stress patterns

## 🏗️ Project Structure

```
fastapi-finance-app/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database models and setup
│   ├── models.py            # Pydantic models
│   ├── auth.py              # Authentication logic
│   ├── ai_coach.py          # AI coaching service
│   ├── requirements.txt     # Python dependencies
│   └── env_example.txt      # Environment variables template
├── frontend/
│   ├── app/
│   │   ├── page.tsx         # Landing page
│   │   ├── dashboard/       # Dashboard pages
│   │   ├── ai-coach/        # AI Coach interface
│   │   ├── login/           # Authentication pages
│   │   └── signup/
│   ├── components/          # Reusable components
│   ├── lib/                 # Utility functions
│   └── package.json         # Node dependencies
└── README.md
```

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/signup` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user

### Financial Data
- `GET /api/dashboard` - Dashboard summary
- `POST /api/transactions` - Create transaction
- `GET /api/transactions` - Get user transactions
- `POST /api/budgets` - Create budget
- `GET /api/budgets` - Get user budgets
- `POST /api/savings-goals` - Create savings goal
- `GET /api/savings-goals` - Get savings goals

### AI Features
- `POST /api/ai-coach/chat` - Chat with AI coach

### Mood Tracking
- `POST /api/mood-entries` - Create mood entry
- `GET /api/mood-entries` - Get mood history

## 🚀 Deployment

### Backend Deployment
1. Set up PostgreSQL database
2. Configure environment variables
3. Deploy to your preferred platform (AWS, Heroku, etc.)

### Frontend Deployment
1. Build the application: `npm run build`
2. Deploy to Vercel, Netlify, or your preferred platform

## 🔮 Future Features

- [ ] Banking integration with Plaid/TrueLayer
- [ ] Local cost-of-living data integration
- [ ] Government program database
- [ ] Advanced analytics and reporting
- [ ] Mobile app (React Native)
- [ ] Real-time notifications
- [ ] Social features and community

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support, email your-email@example.com or create an issue in the repository.

---

**Note**: This is a development version. For production use, ensure proper security measures, environment configuration, and database setup.

