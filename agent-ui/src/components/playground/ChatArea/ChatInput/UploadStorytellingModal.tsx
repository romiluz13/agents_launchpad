import { FC } from 'react'
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription
} from '@/components/ui/dialog'
import Icon from '@/components/ui/icon'

const steps = [
  {
    label: 'Uploading file...',
    icon: 'plus-icon',
    color: 'primaryAccent',
  },
  {
    label: 'Saving to MongoDB...',
    icon: 'mongodb',
    color: 'green-600',
  },
  {
    label: 'Vectorizing with Voyage AI...',
    icon: 'voyageai',
    color: 'cyan-400',
  },
  {
    label: 'Ready to RAG!',
    icon: 'check',
    color: 'positive',
  },
]

interface UploadStorytellingModalProps {
  isOpen: boolean
  step: number // 0-3
  onClose?: () => void
}

const UploadStorytellingModal: FC<UploadStorytellingModalProps> = ({ isOpen, step, onClose }) => {
  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="flex flex-col items-center gap-4 py-10 px-8 max-w-xs">
        <DialogHeader>
          <DialogTitle className="text-center text-lg font-bold">
            {steps[step].label}
          </DialogTitle>
        </DialogHeader>
        <div className="flex flex-col items-center gap-4">
          <Icon type={steps[step].icon as any} size="lg" color={steps[step].color} />
          {step < 3 ? (
            <div className="flex items-center gap-1 mt-2">
              <div className="size-2 animate-bounce rounded-full bg-primary/20 [animation-delay:-0.3s] [animation-duration:0.70s]" />
              <div className="size-2 animate-bounce rounded-full bg-primary/20 [animation-delay:-0.10s] [animation-duration:0.70s]" />
              <div className="size-2 animate-bounce rounded-full bg-primary/20 [animation-duration:0.70s]" />
            </div>
          ) : null}
        </div>
        <DialogDescription className="text-center mt-2 text-muted-foreground">
          {step === 0 && 'Your file is being uploaded to the server.'}
          {step === 1 && 'Storing securely in MongoDB.'}
          {step === 2 && 'Generating vector embeddings with Voyage AI.'}
          {step === 3 && 'You can now ask questions about your file!'}
        </DialogDescription>
      </DialogContent>
    </Dialog>
  )
}

export default UploadStorytellingModal 