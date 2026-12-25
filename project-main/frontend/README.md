# Fivora Loan Approval – React Frontend

## 1. Requirements
- Node.js LTS and npm
- Your existing Python backend

## 2. Install
Open PowerShell in this `frontend` folder:
```powershell
npm install
```

## 3. Configure the backend
Copy `.env.example` to `.env` and update:
```env
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_PREDICT_ENDPOINT=/your-real-prediction-route
VITE_DEMO_MODE=true
```
Keep `VITE_DEMO_MODE=true` until you confirm the actual backend endpoint and request schema. Then set it to `false`.

The sample payload is defined in `src/App.jsx` inside `submitApplication()`. Change its field names and values to exactly match your backend Pydantic model/API schema.

## 4. Run
```powershell
npm run dev
```
Open the local URL printed by Vite (usually http://localhost:5173).

## 5. Production build
```powershell
npm run build
```

## Important
- Dashboard figures and recent application rows are sample/demo data, not live MySQL data.
- Demo mode does not make a real loan prediction.
- Do not use this project to make real lending decisions without appropriate validation, security, privacy controls, model governance, and human review.
- Configure CORS in your backend to allow the Vite development origin, usually `http://localhost:5173`.
