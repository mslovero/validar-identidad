# Identity Project

Sistema de validación de identidad con DNI argentino.

## Estructura

```
├── backend/    # API Python (FastAPI) - OCR, validación de DNI, comparación facial
├── mobile/     # App React Native (Android/iOS)
```

## Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.server:app --host 0.0.0.0 --port 9000
```

## Mobile

```bash
cd mobile
npm install
npx react-native run-android
```
