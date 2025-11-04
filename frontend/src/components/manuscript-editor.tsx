'use client';

import { useState, useEffect } from 'react';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';
import { Download, Copy, Check } from 'lucide-react';

interface ManuscriptEditorProps {
  manuscript: string;
  projectId: string;
}

export function ManuscriptEditor({ manuscript, projectId }: ManuscriptEditorProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(manuscript);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (error) {
      console.error('Failed to copy:', error);
    }
  };

  const handleDownload = () => {
    const blob = new Blob([manuscript], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${projectId}_manuscript.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const wordCount = manuscript.split(/\s+/).filter(word => word.length > 0).length;
  const charCount = manuscript.length;

  return (
    <div className="flex flex-col h-full">
      {/* Toolbar */}
      <div className="p-3 border-b flex items-center justify-between bg-muted/30">
        <div className="flex items-center space-x-4">
          <div className="text-sm text-muted-foreground">
            <span className="font-medium text-foreground">{wordCount.toLocaleString()}</span> words
          </div>
          <Separator orientation="vertical" className="h-4" />
          <div className="text-sm text-muted-foreground">
            <span className="font-medium text-foreground">{charCount.toLocaleString()}</span> characters
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <Button
            variant="outline"
            size="sm"
            onClick={handleCopy}
            disabled={!manuscript}
          >
            {copied ? (
              <>
                <Check className="h-4 w-4 mr-2" />
                Copied
              </>
            ) : (
              <>
                <Copy className="h-4 w-4 mr-2" />
                Copy
              </>
            )}
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleDownload}
            disabled={!manuscript}
          >
            <Download className="h-4 w-4 mr-2" />
            Download
          </Button>
        </div>
      </div>

      {/* Content */}
      <ScrollArea className="flex-1">
        <div className="p-8 max-w-4xl mx-auto">
          {manuscript ? (
            <div className="prose prose-slate dark:prose-invert max-w-none">
              <ManuscriptMarkdown content={manuscript} />
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-20 text-center">
              <div className="w-24 h-24 mb-6 rounded-full bg-muted flex items-center justify-center">
                <div className="text-4xl">📝</div>
              </div>
              <h3 className="text-lg font-semibold mb-2">No manuscript yet</h3>
              <p className="text-sm text-muted-foreground max-w-md">
                Start generating your novel using the chat interface on the left.
                Your manuscript will appear here as it's created.
              </p>
            </div>
          )}
        </div>
      </ScrollArea>
    </div>
  );
}

// Simple Markdown renderer
function ManuscriptMarkdown({ content }: { content: string }) {
  const lines = content.split('\n');

  return (
    <>
      {lines.map((line, index) => {
        // Headers
        if (line.startsWith('# ')) {
          return <h1 key={index} className="text-4xl font-bold mt-8 mb-4">{line.slice(2)}</h1>;
        }
        if (line.startsWith('## ')) {
          return <h2 key={index} className="text-3xl font-bold mt-6 mb-3">{line.slice(3)}</h2>;
        }
        if (line.startsWith('### ')) {
          return <h3 key={index} className="text-2xl font-semibold mt-4 mb-2">{line.slice(4)}</h3>;
        }

        // Scene breaks
        if (line.trim() === '* * *') {
          return (
            <div key={index} className="flex justify-center my-8">
              <div className="text-2xl text-muted-foreground">* * *</div>
            </div>
          );
        }

        // Empty lines
        if (line.trim() === '') {
          return <div key={index} className="h-4" />;
        }

        // Blockquotes
        if (line.startsWith('> ')) {
          return (
            <blockquote key={index} className="border-l-4 border-primary pl-4 italic my-4">
              {line.slice(2)}
            </blockquote>
          );
        }

        // Regular paragraphs
        return (
          <p key={index} className="mb-4 leading-7">
            {renderInlineFormatting(line)}
          </p>
        );
      })}
    </>
  );
}

function renderInlineFormatting(text: string) {
  // Simple inline formatting (bold, italic)
  const parts: React.ReactNode[] = [];
  let remaining = text;
  let key = 0;

  while (remaining.length > 0) {
    // Bold
    const boldMatch = remaining.match(/\*\*([^*]+)\*\*/);
    if (boldMatch && boldMatch.index !== undefined) {
      if (boldMatch.index > 0) {
        parts.push(<span key={key++}>{remaining.slice(0, boldMatch.index)}</span>);
      }
      parts.push(<strong key={key++}>{boldMatch[1]}</strong>);
      remaining = remaining.slice(boldMatch.index + boldMatch[0].length);
      continue;
    }

    // Italic
    const italicMatch = remaining.match(/\*([^*]+)\*/);
    if (italicMatch && italicMatch.index !== undefined) {
      if (italicMatch.index > 0) {
        parts.push(<span key={key++}>{remaining.slice(0, italicMatch.index)}</span>);
      }
      parts.push(<em key={key++}>{italicMatch[1]}</em>);
      remaining = remaining.slice(italicMatch.index + italicMatch[0].length);
      continue;
    }

    // No more formatting
    parts.push(<span key={key++}>{remaining}</span>);
    break;
  }

  return <>{parts}</>;
}
