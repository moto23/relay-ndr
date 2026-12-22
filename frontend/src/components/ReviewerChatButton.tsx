import { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useQueryClient } from "@tanstack/react-query";
import { MessageCircle } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { postCustomerAccess } from "../lib/api";
import { Button } from "./ui/Button";
import { ErrorBanner } from "./ui/ErrorBanner";

export function ReviewerChatButton({ id }: { id: string }) {
  const { reviewer, token, identity, setCustomerToken, getCustomerToken } = useAuth();
  const navigate = useNavigate();
  const client = useQueryClient();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>();
  const trigger = useRef<HTMLDivElement>(null);

  async function open() {
    if (busy || !reviewer || identity?.role !== "operator" || !token) return;
    setBusy(true);
    setError(null);
    try {
      if (!getCustomerToken(id)) {
        const result = await postCustomerAccess(token, id);
        if (!trigger.current) return;
        client.removeQueries({ queryKey: ["chat", id] });
        setCustomerToken(id, result.access_token);
      }
      navigate("/chat/" + id);
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div ref={trigger}>
      <Button className="w-full" loading={busy} disabled={busy}
        onClick={() => void open()} icon={<MessageCircle size={16} />}>
        Open customer chat
      </Button>
      {error ? <ErrorBanner error={error} /> : null}
    </div>
  );
}
