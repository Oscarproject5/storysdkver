'use client';

import { useState, useEffect, useRef } from 'react';
import { apiClient, type Project, type ProgressEvent } from '@/lib/api-client';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Card } from '@/components/ui/card';
import { Send, Sparkles, FileText, Map, Layers, BookOpen } from 'lucide-react';

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
}

interface ChatInterfaceProps {
  projectId: string;
  project: Project;
  onManuscriptUpdated: () => void;
}

export function ChatInterface({ projectId, project, onManuscriptUpdated }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);
  const cleanupRef = useRef<(() => void) | null>(null);

  useEffect(() => {
    // Add initial greeting
    setMessages([{
      id: 'welcome',
      role: 'assistant',
      content: 'Welcome to your novel workspace! I can help you generate your story step by step. What would you like to do first?',
      timestamp: new Date(),
    }]);
  }, []);

  useEffect(() => {
    // Scroll to bottom when new messages arrive
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const addMessage = (role: Message['role'], content: string) => {
    setMessages(prev => [
      ...prev,
      {
        id: Date.now().toString(),
        role,
        content,
        timestamp: new Date(),
      }
    ]);
  };

  const handleGenerateConcept = async () => {
    setIsGenerating(true);
    addMessage('user', 'Generate concept');

    try {
      const artifact = await apiClient.generateConcept(projectId, project.user_prompt);
      const concept = artifact.content;

      addMessage('assistant', `✨ **Concept Generated!**\n\n**Genre:** ${concept.genre}\n**Tone:** ${concept.tone}\n**Tagline:** ${concept.tagline}\n\n**Themes:** ${concept.themes.join(', ')}\n\n**Premise:**\n${concept.premise}`);

      onManuscriptUpdated();
    } catch (error) {
      addMessage('system', `Error: ${error instanceof Error ? error.message : 'Failed to generate concept'}`);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleGenerateWorldcast = async () => {
    setIsGenerating(true);
    addMessage('user', 'Generate story bible');

    try {
      const artifact = await apiClient.generateWorldcast(projectId);
      const worldcast = artifact.content;

      addMessage('assistant', `📚 **Story Bible Generated!**\n\n**Characters:** ${worldcast.characters.length}\n**Locations:** ${worldcast.locations.length}\n**Timeline Events:** ${worldcast.timeline.length}\n**World Rules:** ${worldcast.world_rules.length}\n\nYour world is ready! You can now generate the plot outline.`);

      onManuscriptUpdated();
    } catch (error) {
      addMessage('system', `Error: ${error instanceof Error ? error.message : 'Failed to generate worldcast'}`);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleGenerateNovel = async () => {
    setIsGenerating(true);
    addMessage('user', 'Generate complete novel');

    try {
      // Start generation
      await apiClient.startNovelGeneration(projectId);

      addMessage('assistant', '📖 **Novel generation started!**\n\nThis may take a while. I\'ll keep you updated on the progress. You can monitor the progress in real-time.');

      // Set up SSE streaming
      cleanupRef.current = apiClient.streamProgress(
        projectId,
        (event: ProgressEvent) => {
          addMessage('system', `${event.data.message} ${event.data.progress ? `(${Math.round(event.data.progress * 100)}%)` : ''}`);

          if (event.type === 'complete') {
            setIsGenerating(false);
            onManuscriptUpdated();
            addMessage('assistant', '🎉 **Novel generation complete!** Your manuscript is ready in the editor.');
          }
        },
        (error) => {
          addMessage('system', `Error: ${error.message}`);
          setIsGenerating(false);
        },
        () => {
          setIsGenerating(false);
        }
      );
    } catch (error) {
      addMessage('system', `Error: ${error instanceof Error ? error.message : 'Failed to start generation'}`);
      setIsGenerating(false);
    }
  };

  const handleSendMessage = () => {
    if (!input.trim() || isGenerating) return;

    const userMessage = input.trim();
    setInput('');
    addMessage('user', userMessage);

    // Simple command parsing
    const lowerMessage = userMessage.toLowerCase();

    if (lowerMessage.includes('concept')) {
      handleGenerateConcept();
    } else if (lowerMessage.includes('world') || lowerMessage.includes('bible') || lowerMessage.includes('cast')) {
      handleGenerateWorldcast();
    } else if (lowerMessage.includes('novel') || lowerMessage.includes('complete')) {
      handleGenerateNovel();
    } else {
      addMessage('assistant', 'I can help you with:\n\n• **Generate concept** - Create the story concept\n• **Generate worldcast** - Build the story bible\n• **Generate novel** - Create the complete manuscript\n\nWhat would you like to do?');
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Quick Actions */}
      <div className="p-4 border-b bg-muted/30">
        <div className="grid grid-cols-2 gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={handleGenerateConcept}
            disabled={isGenerating}
          >
            <Sparkles className="h-4 w-4 mr-2" />
            Concept
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleGenerateWorldcast}
            disabled={isGenerating}
          >
            <Map className="h-4 w-4 mr-2" />
            Story Bible
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleGenerateNovel}
            disabled={isGenerating}
            className="col-span-2"
          >
            <BookOpen className="h-4 w-4 mr-2" />
            Generate Novel
          </Button>
        </div>
      </div>

      {/* Messages */}
      <ScrollArea className="flex-1 p-4">
        <div ref={scrollRef} className="space-y-4">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <Card className={`max-w-[80%] p-3 ${
                message.role === 'user' ? 'bg-primary text-primary-foreground' :
                message.role === 'system' ? 'bg-muted' :
                'bg-card'
              }`}>
                <div className="text-sm whitespace-pre-wrap">{message.content}</div>
                <div className={`text-xs mt-1 ${
                  message.role === 'user' ? 'text-primary-foreground/70' : 'text-muted-foreground'
                }`}>
                  {message.timestamp.toLocaleTimeString()}
                </div>
              </Card>
            </div>
          ))}
          {isGenerating && (
            <div className="flex justify-start">
              <Card className="p-3 bg-card">
                <div className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-primary rounded-full animate-pulse" />
                  <div className="w-2 h-2 bg-primary rounded-full animate-pulse delay-75" />
                  <div className="w-2 h-2 bg-primary rounded-full animate-pulse delay-150" />
                </div>
              </Card>
            </div>
          )}
        </div>
      </ScrollArea>

      {/* Input */}
      <div className="p-4 border-t">
        <div className="flex space-x-2">
          <Textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSendMessage();
              }
            }}
            placeholder="Ask me to generate content..."
            className="resize-none"
            rows={2}
            disabled={isGenerating}
          />
          <Button
            onClick={handleSendMessage}
            disabled={!input.trim() || isGenerating}
            size="icon"
            className="shrink-0"
          >
            <Send className="h-4 w-4" />
          </Button>
        </div>
        <p className="text-xs text-muted-foreground mt-2">
          Press Enter to send, Shift+Enter for new line
        </p>
      </div>
    </div>
  );
}
