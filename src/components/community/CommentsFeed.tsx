import { useEffect, useState } from "react";
import { supabase } from "@/integrations/supabase/client";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Star, MapPin } from "lucide-react";
import { format } from "date-fns";

interface RouteComment {
  id: string;
  from_location: string;
  to_location: string;
  comment: string;
  safety_rating: number | null;
  created_at: string;
  display_name: string | null;
}

interface CommentsFeedProps {
  refreshKey: number;
  searchFrom: string;
  searchTo: string;
  compact?: boolean;
  limit?: number;
}

const CommentsFeed = ({
  refreshKey,
  searchFrom,
  searchTo,
  compact = false,
  limit = 100,
}: CommentsFeedProps) => {
  const [comments, setComments] = useState<RouteComment[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchComments = async () => {
      setLoading(true);
      let query = supabase
        .from("route_comments")
        .select("*")
        .order("created_at", { ascending: false })
        .limit(compact ? Math.min(limit, 15) : limit);

      if (searchFrom.trim()) {
        query = query.ilike("from_location", `%${searchFrom.trim()}%`);
      }
      if (searchTo.trim()) {
        query = query.ilike("to_location", `%${searchTo.trim()}%`);
      }

      const { data, error } = await query;
      if (!error && data) {
        setComments(data as RouteComment[]);
      }
      setLoading(false);
    };

    fetchComments();
  }, [refreshKey, searchFrom, searchTo, compact, limit]);

  // Group by route pair
  const grouped = comments.reduce<Record<string, RouteComment[]>>((acc, c) => {
    const key = `${c.from_location.toLowerCase()} → ${c.to_location.toLowerCase()}`;
    if (!acc[key]) acc[key] = [];
    acc[key].push(c);
    return acc;
  }, {});

  if (loading) {
    return (
      <div className={compact ? "space-y-3" : "space-y-4"}>
        {[1, 2, 3].map((i) => (
          <div
            key={i}
            className={compact ? "h-16 bg-muted rounded-lg animate-pulse" : "h-24 bg-muted rounded-lg animate-pulse"}
          />
        ))}
      </div>
    );
  }

  if (comments.length === 0) {
    return (
      <div className={compact ? "text-center py-6 text-muted-foreground" : "text-center py-16 text-muted-foreground"}>
        {compact ? "No reviews yet for this route." : "No reviews yet. Be the first to share!"}
      </div>
    );
  }

  return (
    <div className={compact ? "space-y-3" : "space-y-8"}>
      {compact ? (
        <div className="space-y-3">
          {comments.map((c) => (
            <Card key={c.id} className="card-hover">
              <CardContent className="py-3 px-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-foreground">
                    {c.display_name || "Anonymous"}
                  </span>
                  <span className="text-xs text-muted-foreground">
                    {format(new Date(c.created_at), "MMM d, yyyy")}
                  </span>
                </div>
                {c.safety_rating && (
                  <div className="flex gap-0.5 mb-2">
                    {[1, 2, 3, 4, 5].map((s) => (
                      <Star
                        key={s}
                        className={`w-3.5 h-3.5 ${
                          s <= c.safety_rating!
                            ? "fill-accent text-accent"
                            : "text-muted-foreground/30"
                        }`}
                      />
                    ))}
                  </div>
                )}
                <p className="text-sm text-muted-foreground leading-relaxed">
                  {c.comment}
                </p>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : (
        Object.entries(grouped).map(([routeKey, routeComments]) => (
          <div key={routeKey}>
            <div className="flex items-center gap-2 mb-3">
              <MapPin className="w-4 h-4 text-primary" />
              <Badge variant="secondary" className="text-sm capitalize">
                {routeKey}
              </Badge>
              <span className="text-xs text-muted-foreground">
                {routeComments.length} review{routeComments.length > 1 ? "s" : ""}
              </span>
            </div>
            <div className="space-y-3 pl-2 border-l-2 border-border ml-2">
              {routeComments.map((c) => (
                <Card key={c.id} className="card-hover">
                  <CardContent className="py-4 px-5">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-foreground">
                        {c.display_name || "Anonymous"}
                      </span>
                      <span className="text-xs text-muted-foreground">
                        {format(new Date(c.created_at), "MMM d, yyyy")}
                      </span>
                    </div>
                    {c.safety_rating && (
                      <div className="flex gap-0.5 mb-2">
                        {[1, 2, 3, 4, 5].map((s) => (
                          <Star
                            key={s}
                            className={`w-3.5 h-3.5 ${
                              s <= c.safety_rating!
                                ? "fill-accent text-accent"
                                : "text-muted-foreground/30"
                            }`}
                          />
                        ))}
                      </div>
                    )}
                    <p className="text-sm text-muted-foreground leading-relaxed">
                      {c.comment}
                    </p>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        ))
      )}
    </div>
  );
};

export default CommentsFeed;
