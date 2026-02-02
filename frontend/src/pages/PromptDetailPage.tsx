import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useParams, useNavigate } from 'react-router-dom';
import { toast } from 'sonner';

import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Textarea } from '@/components/ui/textarea';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from '@/components/ui/alert-dialog';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Label } from '@/components/ui/label';

interface Commit {
  hash: string;
  author: string;
  date: string;
  message: string;
}

interface PromptDetail {
  content: string;
  path: string;
  history: Commit[];
}

export const PromptDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [prompt, setPrompt] = useState<PromptDetail | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [editContent, setEditContent] = useState<string>('');
  const [commitMessage, setCommitMessage] = useState<string>('');
  const [isSaving, setIsSaving] = useState<boolean>(false);
  const [activeTab, setActiveTab] = useState<string>("view");

  useEffect(() => {
    const fetchPrompt = async () => {
      try {
        const response = await axios.get<PromptDetail>(`http://localhost:8000/prompts/${id}`);
        setPrompt(response.data);
        setEditContent(response.data.content); // Initialize edit content
      } catch (err) {
        console.error("Failed to fetch prompt details:", err);
        if (axios.isAxiosError(err) && err.response?.status === 404) {
          setError("Prompt not found.");
        } else {
          setError("Failed to load prompt details. Make sure the backend is running and configured correctly.");
        }
        toast("Error", {
          description: "Failed to load prompt details. Check backend connection.",
          variant: "destructive",
        });
      } finally {
        setLoading(false);
      }
    };

    fetchPrompt();
  }, [id]);

  const handleUpdate = async () => {
    setIsSaving(true);
    try {
      await axios.put(`http://localhost:8000/prompts/${id}`, {
        content: editContent,
        commit_message: commitMessage || `Update ${prompt?.path}`,
      });
      toast("Success", {
        description: "Prompt updated successfully!",
      });
      // Refetch prompt to get latest content and history
      const response = await axios.get<PromptDetail>(`http://localhost:8000/prompts/${id}`);
      setPrompt(response.data);
      setCommitMessage(''); // Clear commit message after successful update
      setActiveTab("view"); // Switch back to view tab
    } catch (err) {
      console.error("Failed to update prompt:", err);
      if (axios.isAxiosError(err) && err.response) {
        toast("Error", {
          description: `Failed to update prompt: ${err.response.data.detail || err.message}`,
          variant: "destructive",
        });
      } else {
        toast("Error", {
          description: `An unexpected error occurred: ${err instanceof Error ? err.message : 'Unknown error'}`,
          variant: "destructive",
        });
      }
    } finally {
      setIsSaving(false);
    }
  };

  if (loading) {
    return <div className="text-center text-lg mt-8">Loading prompt...</div>;
  }

  if (error) {
    return <div className="text-center text-red-500 text-lg mt-8">{error}</div>;
  }

  if (!prompt) {
    return <div className="text-center text-lg mt-8">Prompt not found or an error occurred.</div>;
  }

  return (
    <div className="container mx-auto p-4">
      <h1 className="text-3xl font-bold mb-6">Prompt: {prompt.path}</h1>

      <Tabs defaultValue="view" onValueChange={setActiveTab} value={activeTab}>
        <TabsList className="grid w-full grid-cols-2 max-w-sm">
          <TabsTrigger value="view">View</TabsTrigger>
          <TabsTrigger value="edit">Edit</TabsTrigger>
        </TabsList>

        <TabsContent value="view">
          <Card className="mt-4">
            <CardHeader>
              <CardTitle>Prompt Content</CardTitle>
            </CardHeader>
            <CardContent>
              <pre className="whitespace-pre-wrap font-mono text-sm bg-muted p-4 rounded-md">
                {prompt.content}
              </pre>
            </CardContent>
          </Card>

          <Card className="mt-6">
            <CardHeader>
              <CardTitle>Version History</CardTitle>
            </CardHeader>
            <CardContent>
              {prompt.history.length === 0 ? (
                <p>No history available for this prompt.</p>
              ) : (
                <div className="space-y-4">
                  {prompt.history.map((commit, index) => (
                    <div key={commit.hash} className="border-b pb-2 last:border-b-0">
                      <div className="flex items-center text-sm text-muted-foreground">
                        <Badge variant="secondary" className="mr-2">{commit.hash.substring(0, 7)}</Badge>
                        <span>{new Date(commit.date).toLocaleString()} by {commit.author}</span>
                      </div>
                      <p className="mt-1 text-primary">{commit.message}</p>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="edit">
          <Card className="mt-4">
            <CardHeader>
              <CardTitle>Edit Prompt</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid gap-4">
                <div>
                  <Label htmlFor="editContent">Prompt Content</Label>
                  <Textarea
                    id="editContent"
                    value={editContent}
                    onChange={(e) => setEditContent(e.target.value)}
                    rows={15}
                    className="font-mono"
                  />
                </div>
                <div>
                  <Label htmlFor="commitMessage">Commit Message</Label>
                  <Input
                    id="commitMessage"
                    type="text"
                    value={commitMessage}
                    onChange={(e) => setCommitMessage(e.target.value)}
                    placeholder={`Update ${prompt.path}`}
                  />
                </div>
                <AlertDialog>
                  <AlertDialogTrigger asChild>
                    <Button disabled={isSaving}>
                      {isSaving ? 'Saving...' : 'Update Prompt'}
                    </Button>
                  </AlertDialogTrigger>
                  <AlertDialogContent>
                    <AlertDialogHeader>
                      <AlertDialogTitle>Are you absolutely sure?</AlertDialogTitle>
                      <AlertDialogDescription>
                        This action will commit your changes to the Git repository. Ensure your changes are correct before proceeding.
                      </AlertDialogDescription>
                    </AlertDialogHeader>
                    <AlertDialogFooter>
                      <AlertDialogCancel>Cancel</AlertDialogCancel>
                      <AlertDialogAction onClick={handleUpdate}>Continue</AlertDialogAction>
                    </AlertDialogFooter>
                  </AlertDialogContent>
                </AlertDialog>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};
