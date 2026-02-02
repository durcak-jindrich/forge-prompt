import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { toast } from 'sonner'; // Using toast from sonner
import { Button } from '@/components/ui/button';

interface Prompt {
  id: string;
  path: string;
}

export const HomePage: React.FC = () => {
  const [prompts, setPrompts] = useState<Prompt[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchPrompts = async () => {
      try {
        const response = await axios.get<Prompt[]>('http://localhost:8000/prompts');
        setPrompts(response.data);
      } catch (err) {
        console.error("Failed to fetch prompts:", err);
        setError("Failed to load prompts. Make sure the backend is running and configured correctly.");
        toast("Error", {
          description: "Failed to load prompts. Check backend connection.",
          action: {
            label: "Retry",
            onClick: () => window.location.reload(),
          },
        });
      } finally {
        setLoading(false);
      }
    };

    fetchPrompts();
  }, []); // Removed toast from dependency array as it's a direct import now

  if (loading) {
    return <div className="text-center text-lg">Loading prompts...</div>;
  }

  if (error) {
    return <div className="text-center text-red-500 text-lg">{error}</div>;
  }

  if (prompts.length === 0) {
    return (
      <div className="text-center p-8">
        <h2 className="text-2xl font-bold mb-4">No Prompts Found</h2>
        <p className="text-muted-foreground mb-6">
          It looks like your repository is empty or no prompt files (`.txt`, `.md`) were found.
        </p>
        <Button asChild>
          <Link to="/create">Create Your First Prompt</Link>
        </Button>
      </div>
    );
  }

  return (
    <div className="container mx-auto p-4">
      <h1 className="text-3xl font-bold mb-6">Prompt Library</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {prompts.map((prompt) => (
          <Link key={prompt.id} to={`/prompts/${prompt.id}`}>
            <Card className="hover:bg-accent transition-colors">
              <CardHeader>
                <CardTitle>{prompt.path}</CardTitle>
                <CardDescription>
                  View details and history
                </CardDescription>
              </CardHeader>
              <CardContent>
                {/* You can add a snippet of the prompt content here if desired */}
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>
    </div>
  );
};
