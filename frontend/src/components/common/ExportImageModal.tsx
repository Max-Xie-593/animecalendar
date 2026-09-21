import React, { useState } from 'react';
import { toPng } from 'html-to-image';
import { Download, Loader2 } from 'lucide-react';
import { Modal } from '../ui/Modal';
import { Button } from '../ui/Button';

export interface ExportImageModalProps {
  isOpen: boolean;
  onClose: () => void;
  targetRef: React.RefObject<HTMLDivElement>;
  season: string;
  year: number;
}

export const ExportImageModal: React.FC<ExportImageModalProps> = ({
  isOpen,
  onClose,
  targetRef,
  season,
  year,
}) => {
  const [isExporting, setIsExporting] = useState(false);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  const handleGenerate = async () => {
    if (!targetRef.current) return;
    setIsExporting(true);

    try {
      const dataUrl = await toPng(targetRef.current, {
        cacheBust: true,
        quality: 0.95,
        backgroundColor: '#121218',
        filter: (node) => {
          // Exclude export buttons or navigation inside capture if tagged
          if (node instanceof HTMLElement && node.classList.contains('no-export')) {
            return false;
          }
          return true;
        },
      });

      setPreviewUrl(dataUrl);
    } catch (err) {
      console.error('Failed to export image:', err);
    } finally {
      setIsExporting(false);
    }
  };

  const handleDownload = () => {
    if (!previewUrl) return;
    const link = document.createElement('a');
    link.download = `AnimeCalendar_${season}_${year}.png`;
    link.href = previewUrl;
    link.click();
    onClose();
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Export Schedule Wallpaper"
      maxWidth="2xl"
    >
      <div className="space-y-4 text-center">
        <p className="text-sm text-white/70">
          Generate a high-resolution PNG image of your {season.toUpperCase()} {year} schedule to save as a desktop wallpaper or share with friends.
        </p>

        {previewUrl ? (
          <div className="space-y-4">
            <div className="max-h-80 overflow-auto rounded-xl border border-white/15 p-2 bg-black/40">
              <img
                src={previewUrl}
                alt="Schedule Preview"
                className="w-full h-auto rounded shadow-lg"
              />
            </div>
            <div className="flex justify-center gap-3">
              <Button variant="secondary" onClick={() => setPreviewUrl(null)}>
                Regenerate
              </Button>
              <Button variant="primary" icon={<Download size={16} />} onClick={handleDownload}>
                Download PNG
              </Button>
            </div>
          </div>
        ) : (
          <div className="py-8 flex flex-col items-center justify-center gap-4">
            <Button
              variant="primary"
              size="lg"
              icon={isExporting ? <Loader2 size={18} className="animate-spin" /> : <Download size={18} />}
              disabled={isExporting}
              onClick={handleGenerate}
            >
              {isExporting ? 'Capturing High-Res Image...' : 'Generate Image Preview'}
            </Button>
          </div>
        )}
      </div>
    </Modal>
  );
};
