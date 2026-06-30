import { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload as UploadIcon, Image, Video, FileText, CheckCircle, Loader2 } from 'lucide-react';
import { uploadImage, uploadVideo, uploadManual } from '../services/api';
import { UploadZone } from '../components/UploadZone';
import { useToast } from '../context/ToastContext';
import { Button } from '../components/ui/button';
import { Card } from '../components/ui/card';

type UploadType = 'image' | 'video' | 'manual';

const UPLOAD_CONFIG: Record<UploadType, { label: string; description: string; accept: string; maxSize: number; icon: React.ReactNode }> = {
  image: { label: 'Image Upload', description: 'Upload thermal or visual images for vision agent analysis', accept: 'image/*', maxSize: 50, icon: <Image size={24} className="text-primary" /> },
  video: { label: 'Video Upload', description: 'Upload thermal imaging videos for temporal analysis', accept: 'video/*', maxSize: 500, icon: <Video size={24} className="text-primary" /> },
  manual: { label: 'Manual Upload', description: 'Upload PDF maintenance manuals for RAG indexing', accept: '.pdf', maxSize: 200, icon: <FileText size={24} className="text-primary" /> },
};

export default function Upload() {
  const [type, setType] = useState<UploadType>('image');
  const [uploads, setUploads] = useState<{ file: File; progress: number; status: string }[]>([]);
  const navigate = useNavigate();
  const toast = useToast();

  const handleUpload = useCallback(
    async (file: File) => {
      setUploads((prev) => [...prev, { file, progress: 0, status: 'uploading' }]);
      try {
        if (type === 'image') await uploadImage(file, undefined, (p) => updateProgress(file, p));
        else if (type === 'video') await uploadVideo(file, undefined, (p) => updateProgress(file, p));
        else await uploadManual(file, undefined, (p) => updateProgress(file, p));
        setUploads((prev) => prev.map((u) => (u.file === file ? { ...u, status: 'done', progress: 100 } : u)));
        toast('Upload complete.', { type: 'success' });
        if (type === 'image' || type === 'video') navigate('/diagnosis');
      } catch {
        setUploads((prev) => prev.map((u) => (u.file === file ? { ...u, status: 'error' } : u)));
        toast('Upload failed.', { type: 'error' });
      }
    },
    [type, navigate, toast]
  );

  const updateProgress = (file: File, progress: number) => {
    setUploads((prev) => prev.map((u) => (u.file === file ? { ...u, progress } : u)));
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-foreground">Upload Media</h1>
        <p className="text-sm text-muted-foreground">
          Upload images, videos, or maintenance manuals for the diagnostic swarm.
        </p>
      </div>

      <div className="flex gap-2">
        {(Object.keys(UPLOAD_CONFIG) as UploadType[]).map((t) => (
          <button
            key={t}
            onClick={() => setType(t)}
            className={`rounded-lg px-4 py-2 text-sm font-medium transition-colors ${
              type === t ? 'bg-primary text-primary-foreground' : 'bg-secondary text-muted-foreground hover:text-foreground'
            }`}
          >
            {UPLOAD_CONFIG[t].label}
          </button>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="p-6">
          <div className="mb-4 flex items-center gap-3">
            {UPLOAD_CONFIG[type].icon}
            <div>
              <h3 className="font-semibold text-foreground">{UPLOAD_CONFIG[type].label}</h3>
              <p className="text-xs text-muted-foreground">{UPLOAD_CONFIG[type].description}</p>
            </div>
          </div>
          <UploadZone
            onUpload={handleUpload}
            accept={UPLOAD_CONFIG[type].accept}
            maxSizeMB={UPLOAD_CONFIG[type].maxSize}
          />
        </Card>

        <Card className="p-6">
          <h3 className="font-semibold text-foreground">Recent Uploads</h3>
          <div className="mt-4 space-y-3">
            {uploads.length === 0 && (
              <p className="text-sm text-muted-foreground">No uploads yet in this session.</p>
            )}
            {uploads.map((u) => (
              <div key={u.file.name} className="flex items-center gap-3 rounded-lg border border-border p-3">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-secondary text-lg">
                  {u.file.type.startsWith('image') ? '🖼' : u.file.type.startsWith('video') ? '🎥' : '📄'}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="truncate text-sm font-medium text-foreground">{u.file.name}</div>
                  <div className="text-xs text-muted-foreground">{(u.file.size / 1024 / 1024).toFixed(1)} MB</div>
                  {u.status === 'uploading' && (
                    <div className="mt-1.5 h-1.5 overflow-hidden rounded-full bg-secondary">
                      <div className="h-full rounded-full bg-primary transition-all" style={{ width: `${u.progress}%` }} />
                    </div>
                  )}
                </div>
                <div className="shrink-0">
                  {u.status === 'done' && <CheckCircle size={18} className="text-green-600" />}
                  {u.status === 'uploading' && <Loader2 size={18} className="animate-spin text-primary" />}
                  {u.status === 'error' && <span className="text-xs text-destructive">Failed</span>}
                </div>
              </div>
            ))}
          </div>
        </Card>
      </div>
    </div>
  );
}
