import { useState, useCallback } from 'react';
import { motion } from 'framer-motion';
import { FileText, Video, Image as ImageIcon } from 'lucide-react';

export function UploadZone({
  onUpload,
  accept,
  maxSizeMB = 100,
}: {
  onUpload: (file: File) => void;
  accept: string;
  maxSizeMB?: number;
}) {
  const [dragActive, setDragActive] = useState(false);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setDragActive(false);
      const file = e.dataTransfer.files[0];
      if (file) onUpload(file);
    },
    [onUpload]
  );

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) onUpload(file);
  };

  const icon =
    accept.includes('image') ? <ImageIcon size={32} className="text-primary" /> :
    accept.includes('video') ? <Video size={32} className="text-primary" /> :
    <FileText size={32} className="text-primary" />;

  return (
    <motion.div
      whileHover={{ scale: 1.01 }}
      onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
      onDragLeave={() => setDragActive(false)}
      onDrop={handleDrop}
      className={`relative cursor-pointer rounded-xl border-2 border-dashed p-8 text-center transition-colors ${
        dragActive ? 'border-primary bg-primary/5' : 'border-border hover:border-primary/50 hover:bg-secondary/30'
      }`}
    >
      <input type="file" accept={accept} onChange={handleChange} className="absolute inset-0 cursor-pointer opacity-0" />
      <div className="mx-auto flex w-16 flex-col items-center justify-center rounded-full bg-secondary">
        {icon}
      </div>
      <p className="mt-4 text-sm font-medium text-foreground">Drag & drop or click to upload</p>
      <p className="mt-1 text-xs text-muted-foreground">
        Max {maxSizeMB}MB · Supported formats selected
      </p>
    </motion.div>
  );
}
