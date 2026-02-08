// app/layout.js
import './globals.css';

export const metadata = {
  title: 'Todo App',
  description: 'A modern, responsive todo application',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  );
}