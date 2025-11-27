import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Database, CheckCircle, FileText, Send } from "lucide-react";
import { formatDistanceToNow } from "date-fns";
import type { AgentActivityWithClaim } from "@shared/schema";

interface AgentActivityTimelineProps {
  activities: AgentActivityWithClaim[];
}

export function AgentActivityTimeline({ activities }: AgentActivityTimelineProps) {
  const getAgentIcon = (agentType: string) => {
    switch (agentType) {
      case "data_collection":
        return Database;
      case "fact_verification":
        return CheckCircle;
      case "contextual_explanation":
        return FileText;
      case "public_communication":
        return Send;
      default:
        return Database;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case "completed":
        return "bg-verified text-verified-foreground";
      case "processing":
        return "bg-under-review text-under-review-foreground";
      case "failed":
        return "bg-false text-false-foreground";
      default:
        return "bg-secondary text-secondary-foreground";
    }
  };

  return (
    <Card className="p-6">
      <h3 className="text-xl font-semibold mb-6">Agent Activity</h3>
      <div className="space-y-4" data-testid="agent-activity-timeline">
        {activities.length === 0 ? (
          <div className="text-center py-8 text-muted-foreground">
            No agent activity yet
          </div>
        ) : (
          activities.map((activity) => {
            const Icon = getAgentIcon(activity.agentType);
            return (
              <div
                key={activity.id}
                className="flex gap-4 relative"
                data-testid={`activity-${activity.id}`}
              >
                <div className="flex flex-col items-center">
                  <div className="w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
                    <Icon className="h-5 w-5 text-primary" aria-hidden="true" />
                  </div>
                  {activities.indexOf(activity) !== activities.length - 1 && (
                    <div className="w-px h-full bg-border mt-2" />
                  )}
                </div>

                <div className="flex-1 pb-4">
                  <div className="flex items-start justify-between gap-4 mb-2">
                    <div>
                      <div className="font-medium capitalize">
                        {activity.agentType.replace(/_/g, " ")}
                      </div>
                      <div className="text-sm text-muted-foreground mt-0.5">
                        {activity.action}
                      </div>
                    </div>
                    <Badge
                      className={`${getStatusColor(activity.status)} font-medium text-xs`}
                      data-testid={`badge-status-${activity.id}`}
                    >
                      {activity.status}
                    </Badge>
                  </div>

                  {activity.claimText && (
                    <div className="text-xs text-muted-foreground bg-muted/30 p-2 rounded-md mt-2">
                      Claim: {activity.claimText.substring(0, 100)}
                      {activity.claimText.length > 100 && "..."}
                    </div>
                  )}

                  <div className="text-xs text-muted-foreground mt-2">
                    {formatDistanceToNow(new Date(activity.timestamp), { addSuffix: true })}
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </Card>
  );
}
