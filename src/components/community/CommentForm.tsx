import { useState } from "react";
import { supabase } from "@/integrations/supabase/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Star } from "lucide-react";
import { toast } from "sonner";

interface CommentFormProps {
  onCommentAdded: () => void;
}

const CommentForm = ({ onCommentAdded }: CommentFormProps) => {
  const [name, setName] = useState("");
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [comment, setComment] = useState("");
  const [rating, setRating] = useState<number | null>(null);
  const [hoveredStar, setHoveredStar] = useState<number | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const trimmedName = name.trim();
    const trimmedFrom = from.trim();
    const trimmedTo = to.trim();
    const trimmedComment = comment.trim();

    if (!trimmedName || !trimmedFrom || !trimmedTo || !trimmedComment) {
      toast.error("Please fill in all required fields");
      return;
    }
    if (trimmedComment.length > 500) {
      toast.error("Comment must be 500 characters or less");
      return;
    }

    setSubmitting(true);
    const { error } = await supabase.from("route_comments").insert({
      display_name: trimmedName,
      from_location: trimmedFrom,
      to_location: trimmedTo,
      comment: trimmedComment,
      safety_rating: rating,
    });

    setSubmitting(false);
    if (error) {
      toast.error("Failed to post comment");
      console.error(error);
      return;
    }
    toast.success("Comment posted!");
    setFrom("");
    setTo("");
    setComment("");
    setRating(null);
    onCommentAdded();
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Share Your Route Review</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            placeholder="Your name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            maxLength={50}
            required
          />

          <div className="flex gap-3">
            <Input
              placeholder="From (e.g. Thane)"
              value={from}
              onChange={(e) => setFrom(e.target.value)}
              maxLength={100}
              required
              className="flex-1"
            />
            <span className="self-center text-muted-foreground font-medium">→</span>
            <Input
              placeholder="To (e.g. Dombivli)"
              value={to}
              onChange={(e) => setTo(e.target.value)}
              maxLength={100}
              required
              className="flex-1"
            />
          </div>

          <Textarea
            placeholder="Share safety tips, conditions, or your experience… (max 500 chars)"
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            maxLength={500}
            required
            rows={3}
          />
          <p className="text-xs text-muted-foreground text-right">
            {comment.length}/500
          </p>

          {/* Star rating */}
          <div className="flex items-center gap-2">
            <span className="text-sm text-muted-foreground">Safety rating (optional):</span>
            <div className="flex gap-0.5">
              {[1, 2, 3, 4, 5].map((star) => (
                <button
                  key={star}
                  type="button"
                  onClick={() => setRating(rating === star ? null : star)}
                  onMouseEnter={() => setHoveredStar(star)}
                  onMouseLeave={() => setHoveredStar(null)}
                  className="p-0.5 transition-colors"
                >
                  <Star
                    className={`w-5 h-5 ${
                      (hoveredStar ?? rating ?? 0) >= star
                        ? "fill-accent text-accent"
                        : "text-muted-foreground/40"
                    }`}
                  />
                </button>
              ))}
            </div>
          </div>

          <Button type="submit" variant="safe" disabled={submitting} className="w-full">
            {submitting ? "Posting…" : "Post Review"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
};

export default CommentForm;
