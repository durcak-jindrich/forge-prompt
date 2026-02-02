import React, { useState } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { toast } from 'sonner';

import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';

export const CreatePromptPage: React.FC = () => {
  const [path, setPath] = useState<string>('');
  const [content, setContent] = useState<string>('');
  const [commitMessage, setCommitMessage] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await axios.post('http://localhost:8000/prompts', {
        path,
        content,
        commit_message: commitMessage,
      });
      toast("Success", {
        description: "Prompt created successfully!",
      });
      navigate('/');
    } catch (err) {
      console.error("Failed to create prompt:", err);
      if (axios.isAxiosError(err) && err.response) {
        toast("Error", {
          description: `Failed to create prompt: ${err.response.data.detail || err.message}`,
          variant: "destructive",
        });
      } else {
        toast("Error", {
          description: `An unexpected error occurred: ${err instanceof Error ? err.message : 'Unknown error'}`,
          variant: "destructive",
        });
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container mx-auto p-4 max-w-2xl">
      <Card>
        <CardHeader>
          <CardTitle className="text-2xl font-bold">Create New Prompt</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <Label htmlFor="path">Prompt Path (e.g., `category/my-prompt.txt`)</Label>
              <Input
                id="path"
                type="text"
                value={path}
                onChange={(e) => setPath(e.target.value)}
                required
                placeholder="e.g., greetings/hello-world.txt"
              />
            </div>
            <div>
              <Label htmlFor="content">Prompt Content</Label>
              <Textarea
                id="content"
                value={content}
                onChange={(e) => setContent(e.target.value)}
                required
                rows={10}
                placeholder="Enter your prompt text here..."
              />
            </div>
            <div>
              <Label htmlFor="commitMessage">Commit Message</Label>
              <Input
                id="commitMessage"
                type="text"
                value={commitMessage}
                onChange={(e) => setCommitMessage(e.target.value)}
                required
                placeholder="e.g., Add initial hello world prompt"
              />
            </div>
            <Button type="submit" disabled={loading}>
              {loading ? 'Creating...' : 'Create Prompt'}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
};
