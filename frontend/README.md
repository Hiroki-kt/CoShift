# Shift Scheduling Frontend

Next.js 14 frontend for the Shift Scheduling MVP.

## Prerequisites

- Node.js 22+
- Next.js 14.2.18 (installed globally)

## Quick Start

### 1. Install Next.js globally

```bash
npm install -g next@14.2.18
```

### 2. Install dependencies

```bash
npm install
```

### 3. Run the development server

```bash
npm run dev
```

## Available Commands

```bash
npm run dev      # Start development server
npm run build    # Build for production
npm run start    # Start production server
npm run lint     # Run ESLint
```

## Project Structure

```
frontend/
├── app/                 # Next.js App Router
│   ├── globals.css     # Global styles
│   ├── layout.tsx      # Root layout
│   └── page.tsx        # Home page
├── components/         # React components
│   ├── ConstraintEditor.tsx
│   ├── ScheduleGrid.tsx
│   ├── ViolationPanel.tsx
│   └── SuggestionPanel.tsx
├── public/            # Static assets
├── package.json       # Dependencies
├── next.config.js     # Next.js configuration
├── tailwind.config.js # Tailwind CSS configuration
└── tsconfig.json      # TypeScript configuration
```

## Development

### Using Next.js CLI

Since Next.js is installed globally, you can use the `next` command directly:

```bash
next dev          # Start development server
next build        # Build for production
next start        # Start production server
next lint         # Run ESLint
```

### Environment Variables

Create a `.env.local` file:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Docker

### Build and run with Docker

```bash
# Build the image
docker build -t shift-scheduling-frontend .

# Run the container
docker run -p 3000:3000 shift-scheduling-frontend
```

### Using Docker Compose

```bash
# From the root directory
docker-compose up frontend
```

## Deployment

### GCP Cloud Run

```bash
# Build and deploy
gcloud run deploy shift-scheduling-frontend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## Troubleshooting

### Common Issues

1. **Next.js not found**: Make sure Next.js is installed globally with `npm install -g next@14.2.18`
2. **Build errors**: Check that all dependencies are installed with `npm install`
3. **TypeScript errors**: Run `npm run lint` to check for issues

### Performance Tips

- Use `next build` for production builds
- Enable static optimization where possible
- Use Next.js Image component for optimized images

## Contributing

1. Install Next.js globally: `npm install -g next@14.2.18`
2. Install dependencies: `npm install`
3. Make your changes
4. Run tests: `npm run lint`
5. Build: `npm run build`
6. Commit your changes

## License

This project is licensed under the MIT License.
