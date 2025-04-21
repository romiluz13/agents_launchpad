'use client'
import { useState, useRef } from 'react'
import { toast } from 'sonner'
import { TextArea } from '@/components/ui/textarea'
import { Button } from '@/components/ui/button'
import { usePlaygroundStore } from '@/store'
import useAIChatStreamHandler from '@/hooks/useAIStreamHandler'
import { useQueryState } from 'nuqs'
import Icon from '@/components/ui/icon'
import UploadStorytellingModal from './UploadStorytellingModal'

const ChatInput = () => {
  const { chatInputRef } = usePlaygroundStore()
  const fileInputRef = useRef<HTMLInputElement>(null)

  const { handleStreamResponse } = useAIChatStreamHandler()
  const [selectedAgent] = useQueryState('agent')
  const [inputMessage, setInputMessage] = useState('')
  const isStreaming = usePlaygroundStore((state) => state.isStreaming)

  // Upload storytelling modal state
  const [isUploading, setIsUploading] = useState(false)
  const [uploadStep, setUploadStep] = useState(0)

  const handleSubmit = async () => {
    if (!inputMessage.trim()) return

    const currentMessage = inputMessage
    setInputMessage('')

    try {
      await handleStreamResponse(currentMessage)
    } catch (error) {
      toast.error(
        `Error in handleSubmit: ${
          error instanceof Error ? error.message : String(error)
        }`
      )
    }
  }

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    const formData = new FormData()
    formData.append('file', file)
    if (selectedAgent) {
      formData.append('agent_id', selectedAgent)
    }
    setIsUploading(true)
    setUploadStep(0)
    try {
      // Step 0: Uploading file
      setUploadStep(0)
      await new Promise((resolve) => setTimeout(resolve, 500))
      // Step 1: Saving to MongoDB
      setUploadStep(1)
      await new Promise((resolve) => setTimeout(resolve, 700))
      // Step 2: Vectorizing with Voyage AI (simulate while waiting for backend)
      setUploadStep(2)
      const res = await fetch('http://localhost:7777/upload', {
        method: 'POST',
        body: formData,
      })
      const data = await res.json()
      await new Promise((resolve) => setTimeout(resolve, 700))
      // Step 3: Ready to RAG!
      setUploadStep(3)
      await new Promise((resolve) => setTimeout(resolve, 900))
      if (res.ok) {
        toast.success(`Uploaded: ${data.filename} (${data.type})`)
      } else {
        toast.error(data.error || 'Upload failed')
      }
    } catch (err) {
      toast.error('Upload failed')
    } finally {
      if (fileInputRef.current) fileInputRef.current.value = ''
      setTimeout(() => {
        setIsUploading(false)
        setUploadStep(0)
      }, 800)
    }
  }

  return (
    <>
      <UploadStorytellingModal isOpen={isUploading} step={uploadStep} />
      <div className="relative mx-auto mb-1 flex w-full max-w-2xl items-end justify-center gap-x-2 font-geist">
        <TextArea
          placeholder={'Ask anything'}
          value={inputMessage}
          onChange={(e) => setInputMessage(e.target.value)}
          onKeyDown={(e) => {
            if (
              e.key === 'Enter' &&
              !e.nativeEvent.isComposing &&
              !e.shiftKey &&
              !isStreaming
            ) {
              e.preventDefault()
              handleSubmit()
            }
          }}
          className="w-full border border-accent bg-primaryAccent px-4 text-sm text-primary focus:border-accent"
          disabled={!selectedAgent}
          ref={chatInputRef}
        />
        <input
          type="file"
          accept=".pdf,.csv,.docx,.json,.txt"
          ref={fileInputRef}
          style={{ display: 'none' }}
          onChange={handleFileChange}
        />
        <Button
          onClick={() => fileInputRef.current?.click()}
          disabled={isStreaming || isUploading || selectedAgent !== 'file_uploader_agent_001'}
          size="icon"
          className="rounded-xl bg-secondary p-5 text-primaryAccent"
          title="Upload file"
        >
          <Icon type="plus-icon" color="primaryAccent" />
        </Button>
        <Button
          onClick={handleSubmit}
          disabled={!selectedAgent || !inputMessage.trim() || isStreaming}
          size="icon"
          className="rounded-xl bg-primary p-5 text-primaryAccent"
        >
          <Icon type="send" color="primaryAccent" />
        </Button>
      </div>
    </>
  )
}

export default ChatInput
