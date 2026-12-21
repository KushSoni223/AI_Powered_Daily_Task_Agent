"use client";

import { FormEvent, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, FileText, Send, Trash2, Upload } from "lucide-react";
import {
  askProjectAssistant,
  createProjectConversation,
  deleteProjectConversation,
  deleteProjectDocument,
  getConversationHistory,
  getProjectConversations,
  getProjectDocuments,
  uploadProjectDocument,
  ProjectDocument,
  ProjectConversation,
  ProjectConversationMessage,
  ProjectAssistantResponse,
} from "@/src/features/projects/project-assistant.service";

export default function ProjectAssistantPage() {
  const params = useParams();
  const projectId = Number(params.projectId);
  const [documents, setDocuments] = useState<ProjectDocument[]>([]);
  const [conversations, setConversations] = useState<ProjectConversation[]>([]);
  const [conversationId, setConversationId] = useState<number | null>(null);
  const [messages, setMessages] = useState<ProjectConversationMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<ProjectAssistantResponse | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const refresh = async () => {
    if (!Number.isInteger(projectId)) return;
    try {
      const [docs, convs] = await Promise.all([
        getProjectDocuments(projectId),
        getProjectConversations(projectId),
      ]);
      setDocuments(docs.documents);
      setConversations(convs);
      if (!conversationId && convs.length > 0) setConversationId(convs[0].id);
    } catch {
      setError("Unable to load project assistant data.");
    }
  };

  useEffect(() => {
    if (!Number.isInteger(projectId)) return;

    Promise.all([
      getProjectDocuments(projectId),
      getProjectConversations(projectId),
    ])
      .then(([docs, convs]) => {
        setDocuments(docs.documents);
        setConversations(convs);
        setConversationId((current) =>
          current ?? convs[0]?.id ?? null
        );
      })
      .catch(() => {
        setError("Unable to load project assistant data.");
      });
  }, [projectId]);

  useEffect(() => {
    if (!conversationId) return;
    getConversationHistory(projectId, conversationId)
      .then((history) => setMessages(history.messages))
      .catch(() => setMessages([]));
  }, [projectId, conversationId]);

  const upload = async (event: FormEvent) => {
    event.preventDefault();
    if (!file) return;
    setLoading(true);
    setError("");
    try {
      await uploadProjectDocument(projectId, file);
      setFile(null);
      await refresh();
    } catch {
      setError("Unable to upload the project document.");
    } finally {
      setLoading(false);
    }
  };

  const createConversation = async () => {
    setLoading(true);
    setError("");
    try {
      const conversation = await createProjectConversation(projectId);
      setConversations((current) => [conversation, ...current]);
      setConversationId(conversation.id);
      setMessages([]);
    } catch {
      setError("Unable to create a conversation.");
    } finally {
      setLoading(false);
    }
  };

  const ask = async (event: FormEvent) => {
    event.preventDefault();
    if (!conversationId || !question.trim()) return;
    setLoading(true);
    setError("");
    try {
      const response = await askProjectAssistant(projectId, conversationId, question.trim());
      setAnswer(response);
      setQuestion("");
      const history = await getConversationHistory(projectId, conversationId);
      setMessages(history.messages);
    } catch {
      setError("Unable to answer the question.");
    } finally {
      setLoading(false);
    }
  };

  const removeDocument = async (documentId: string) => {
    try {
      await deleteProjectDocument(projectId, documentId);
      await refresh();
    } catch {
      setError("Unable to delete the document.");
    }
  };

  const removeConversation = async (id: number) => {
    try {
      await deleteProjectConversation(projectId, id);
      const remaining = conversations.filter((item) => item.id !== id);
      setConversations(remaining);
      setConversationId(remaining[0]?.id ?? null);
      setMessages([]);
    } catch {
      setError("Unable to delete the conversation.");
    }
  };

  return (
    <div className="space-y-6">
      <Link href={`/dashboard/projects/${projectId}`} className="inline-flex items-center gap-2 text-sm text-slate-500"><ArrowLeft className="h-4 w-4" />Back to Project</Link>
      <div><p className="text-sm font-medium text-blue-600">PROJECT AI</p><h1 className="mt-2 text-2xl font-bold text-slate-900">Project Assistant</h1></div>
      {error && <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}

      <div className="grid gap-6 lg:grid-cols-[320px_1fr]">
        <aside className="space-y-5">
          <section className="rounded-xl border border-slate-200 bg-white p-5">
            <h2 className="font-semibold text-slate-900">Documents</h2>
            <form onSubmit={upload} className="mt-4 space-y-3">
              <input type="file" onChange={(event) => setFile(event.target.files?.[0] ?? null)} className="block w-full text-xs text-slate-500" />
              <button disabled={loading || !file} className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 px-3 py-2 text-sm text-white disabled:opacity-50"><Upload className="h-4 w-4" />Upload</button>
            </form>
            <div className="mt-4 space-y-2">
              {documents.map((document) => (
                <div key={document.document_id} className="flex items-center gap-2 rounded-lg bg-slate-50 p-3">
                  <FileText className="h-4 w-4 shrink-0 text-blue-600" />
                  <div className="min-w-0 flex-1"><p className="truncate text-xs font-medium">{document.filename}</p><p className="text-xs text-slate-400">{document.total_chunks} chunks</p></div>
                  <button onClick={() => removeDocument(document.document_id)} aria-label={`Delete ${document.filename}`} className="text-red-600"><Trash2 className="h-4 w-4" /></button>
                </div>
              ))}
              {documents.length === 0 && <p className="text-xs text-slate-500">No documents uploaded.</p>}
            </div>
          </section>
          <section className="rounded-xl border border-slate-200 bg-white p-5">
            <div className="flex items-center justify-between"><h2 className="font-semibold">Conversations</h2><button onClick={createConversation} className="text-xs font-medium text-blue-600">New</button></div>
            <div className="mt-3 space-y-2">
              {conversations.map((conversation) => (
                <div key={conversation.id} className={`flex items-center rounded-lg p-2 ${conversationId === conversation.id ? "bg-blue-50" : "bg-slate-50"}`}>
                  <button onClick={() => setConversationId(conversation.id)} className="flex-1 text-left text-xs font-medium">{conversation.title}</button>
                  <button onClick={() => removeConversation(conversation.id)} className="p-1 text-red-600"><Trash2 className="h-3.5 w-3.5" /></button>
                </div>
              ))}
              {conversations.length === 0 && <p className="text-xs text-slate-500">Create a conversation to begin.</p>}
            </div>
          </section>
        </aside>

        <section className="flex min-h-[520px] flex-col rounded-xl border border-slate-200 bg-white">
          <div className="flex-1 space-y-4 overflow-y-auto p-5">
            {messages.map((message) => <div key={message.id} className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm ${message.role === "user" ? "ml-auto bg-blue-600 text-white" : "bg-slate-100 text-slate-800"}`}>{message.content}</div>)}
            {answer && <div className="rounded-xl border border-blue-100 bg-blue-50 p-4"><p className="text-sm font-medium text-slate-900">Latest answer</p><p className="mt-2 text-sm leading-6 text-slate-700">{answer.answer}</p>{answer.sources.length > 0 && <p className="mt-3 text-xs text-slate-500">Sources: {answer.sources.map((source) => source.filename).join(", ")}</p>}</div>}
          </div>
          <form onSubmit={ask} className="flex gap-3 border-t border-slate-200 p-4">
            <input value={question} onChange={(event) => setQuestion(event.target.value)} disabled={!conversationId || loading} placeholder={conversationId ? "Ask about your project documents..." : "Create a conversation first"} className="flex-1 rounded-lg border border-slate-300 px-4 py-3 text-sm" />
            <button type="submit" disabled={!conversationId || loading || !question.trim()} className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 text-sm text-white disabled:opacity-50"><Send className="h-4 w-4" />Send</button>
          </form>
        </section>
      </div>
    </div>
  );
}
