import { motion } from "framer-motion";
import { Clock, Ruler, Shield, Lightbulb, Users, AlertTriangle, TrendingUp } from "lucide-react";
import { cn } from "@/lib/utils";

interface RouteCardProps {
  type: "safe" | "fast" | "balanced";
  distance: string;
  duration: string;
  safetyScore: number;
  isSelected?: boolean;
  onClick?: () => void;
  highlights?: {
    lighting: "good" | "moderate" | "poor";
    publicPlaces: number;
    incidents: "low" | "medium" | "high";
  };
}

const RouteCard = ({
  type,
  distance,
  duration,
  safetyScore,
  isSelected = false,
  onClick,
  highlights = {
    lighting: "good",
    publicPlaces: 5,
    incidents: "low",
  },
}: RouteCardProps) => {
  const typeConfig = {
    safe: {
      label: "Safest Route",
      color: "route-safe",
      bgColor: "bg-route-safe/10",
      borderColor: "border-route-safe",
      icon: Shield,
      description: "Prioritizes well-lit areas and public spaces",
    },
    fast: {
      label: "Fastest Route",
      color: "route-fast",
      bgColor: "bg-route-fast/10",
      borderColor: "border-route-fast",
      icon: Clock,
      description: "Shortest travel time",
    },
    balanced: {
      label: "Balanced Route",
      color: "route-balanced",
      bgColor: "bg-route-balanced/10",
      borderColor: "border-route-balanced",
      icon: TrendingUp,
      description: "Optimal mix of safety and speed",
    },
  };

  const config = typeConfig[type];
  const Icon = config.icon;

  const getSafetyBadgeClass = () => {
    if (safetyScore >= 70) return "safety-badge-safe";
    if (safetyScore >= 40) return "safety-badge-caution";
    return "safety-badge-danger";
  };

  const getLightingIcon = () => {
    const colors = {
      good: "text-safe",
      moderate: "text-caution",
      poor: "text-danger",
    };
    return colors[highlights.lighting];
  };

  const getIncidentIcon = () => {
    const colors = {
      low: "text-safe",
      medium: "text-caution",
      high: "text-danger",
    };
    return colors[highlights.incidents];
  };

  const getLightingLabel = () => {
    const labels = {
      good: "Good Lighting",
      moderate: "Moderate Lighting",
      poor: "Poor Lighting",
    };
    return labels[highlights.lighting];
  };

  const getIncidentLabel = () => {
    const labels = {
      low: "Low Risk",
      medium: "Medium Risk",
      high: "High Risk",
    };
    return labels[highlights.incidents];
  };

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.98 }}
      onClick={onClick}
      className={cn(
        "p-4 rounded-xl bg-card border-2 cursor-pointer transition-all duration-200",
        isSelected
          ? `${config.borderColor} shadow-lg shadow-${config.color}/20`
          : "border-border hover:border-muted-foreground/30"
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <div
            className={cn(
              "w-8 h-8 rounded-lg flex items-center justify-center",
              config.bgColor
            )}
          >
            <Icon className={cn("w-4 h-4", `text-${config.color}`)} />
          </div>
          <div>
            <h4 className="text-sm font-semibold text-foreground">{config.label}</h4>
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <span className="flex items-center gap-1">
                <Clock className="w-3 h-3" />
                {duration}
              </span>
              <span>•</span>
              <span className="flex items-center gap-1">
                <Ruler className="w-3 h-3" />
                {distance}
              </span>
            </div>
          </div>
        </div>
        <div className={getSafetyBadgeClass()}>
          <Shield className="w-3 h-3" />
          {safetyScore}
        </div>
      </div>

      {/* Safety highlights */}
      <div className="flex flex-wrap items-center gap-3 pt-3 border-t border-border text-xs">
        <div className="flex items-center gap-1.5">
          <Lightbulb className={cn("w-3.5 h-3.5", getLightingIcon())} />
          <span className="text-muted-foreground">{getLightingLabel()}</span>
        </div>
        <div className="flex items-center gap-1.5">
          <Users className="w-3.5 h-3.5 text-primary" />
          <span className="text-muted-foreground">
            {highlights.publicPlaces} public spots
          </span>
        </div>
        <div className="flex items-center gap-1.5">
          <AlertTriangle className={cn("w-3.5 h-3.5", getIncidentIcon())} />
          <span className="text-muted-foreground">{getIncidentLabel()}</span>
        </div>
      </div>
    </motion.div>
  );
};

export default RouteCard;
