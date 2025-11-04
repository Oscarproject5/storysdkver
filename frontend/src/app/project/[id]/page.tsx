'use client';

import { useEffect, useState } from 'react';
import { useRouter, useParams } from 'next/navigation';
import { useAuthStore } from '@/lib/auth-store';
import { apiClient, type Project, type Artifact } from '@/lib/api-client';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';
import { Progress } from '@/components/ui/progress';
import { ArrowLeft, BookOpen } from 'lucide-react';
import { ChatInterface } from '@/components/chat-interface';
import { ManuscriptEditor } from '@/components/manuscript-editor';

export default function ProjectPage() {
  const router = useRouter();
  const params = useParams();
  const projectId = params.id as string;

  const { isAuthenticated, loadUser } = useAuthStore();
  const [project, setProject] = useState<Project | null>(null);
  const [manuscript, setManuscript] = useState<string>('');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadUser();
  }, [loadUser]);

  useEffect(() => {
    if (!isAuthenticated && !isLoading) {
      router.push('/');
    }
  }, [isAuthenticated, isLoading, router]);

  useEffect(() => {
    if (isAuthenticated && projectId) {
      loadProject();
      loadManuscript();
    }
  }, [isAuthenticated, projectId]);

  const loadProject = async () => {
    try {
      const data = await apiClient.getProject(projectId);
      setProject(data);
    } catch (error) {
      console.error('Failed to load project:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const loadManuscript = async () => {
    try {
      const raw = await apiClient.getArtifactRaw(projectId, 'manuscript');
      setManuscript(typeof raw === 'string' ? raw : '');
    } catch (error) {
      // Manuscript doesn't exist yet
      setManuscript('');
    }
  };

  const handleManuscriptUpdated = () => {
    loadManuscript();
    loadProject();
  };

  if (!isAuthenticated || isLoading) {
    return null;
  }

  if (!project) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="text-muted-foreground">Project not found</div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-screen bg-background">
      {/* Header */}
      <header className="border-b">
        <div className="container mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Button
              variant="ghost"
              size="icon"
              onClick={() => router.push('/dashboard')}
            >
              <ArrowLeft className="h-5 w-5" />
            </Button>
            <div className="flex items-center space-x-2">
              <BookOpen className="h-6 w-6 text-primary" />
              <div>
                <h1 className="font-semibold">
                  {project.title || 'Untitled Project'}
                </h1>
                <p className="text-xs text-muted-foreground">
                  {project.word_count.toLocaleString()} words
                  {project.total_scenes && ` • ${project.completed_scenes}/${project.total_scenes} scenes`}
                </p>
              </div>
            </div>
          </div>

          <div className="flex items-center space-x-4">
            {project.status === 'generating' && project.progress > 0 && (
              <div className="flex items-center space-x-2">
                <Progress value={project.progress * 100} className="w-32" />
                <span className="text-sm text-muted-foreground">
                  {Math.round(project.progress * 100)}%
                </span>
              </div>
            )}
            <div className={`text-xs px-2 py-1 rounded-full ${
              project.status === 'completed' ? 'bg-green-100 text-green-700' :
              project.status === 'generating' ? 'bg-blue-100 text-blue-700' :
              project.status === 'failed' ? 'bg-red-100 text-red-700' :
              'bg-gray-100 text-gray-700'
            }`}>
              {project.status}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content: Split View */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left: Chat Interface */}
        <div className="w-1/2 border-r flex flex-col">
          <ChatInterface
            projectId={projectId}
            project={project}
            onManuscriptUpdated={handleManuscriptUpdated}
          />
        </div>

        {/* Right: Manuscript Editor */}
        <div className="w-1/2 flex flex-col">
          <ManuscriptEditor
            manuscript={manuscript}
            projectId={projectId}
          />
        </div>
      </div>
    </div>
  );
}
