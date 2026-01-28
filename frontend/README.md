# React Frontend

Beautiful apartment-themed dashboard built with React.

## Features

- 🏢 Modern apartment-themed design with background images
- 📊 Interactive charts using Recharts
- 🎨 Professional dark theme with gradient accents
- 📱 Fully responsive design
- ⚡ Fast and smooth animations

## Installation

```bash
npm install
```

## Development

```bash
npm start
```

Opens http://localhost:3000

## Build for Production

```bash
npm run build
```

## Project Structure

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/      # React components
│   │   ├── Navbar.js
│   │   ├── Overview.js
│   │   ├── DataExploration.js
│   │   ├── ModelInsights.js
│   │   ├── Predictions.js
│   │   └── KeyFindings.js
│   ├── styles/          # CSS files
│   ├── App.js           # Main app component
│   └── index.js         # Entry point
└── package.json
```

## API Integration

The frontend communicates with the Flask backend running on port 5000.

API endpoints:
- `/api/overview` - Overview statistics
- `/api/explore` - Data exploration
- `/api/model/importance` - Feature importance
- `/api/predictions` - Generate predictions
- `/api/findings` - Key findings

## Styling

- Custom CSS with apartment-themed backgrounds
- Gradient accents and smooth animations
- Dark theme optimized for data visualization
- Responsive grid layouts

