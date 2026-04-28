import { motion } from "framer-motion";
import { Shield, Zap } from "lucide-react";
import { Slider } from "@/components/ui/slider";

interface SafetySliderProps {
  value: number;
  onChange: (value: number) => void;
}

const SafetySlider = ({ value, onChange }: SafetySliderProps) => {
  const getLabel = () => {
    if (value < 30) return "Fastest Route";
    if (value > 70) return "Safest Route";
    return "Balanced";
  };

  const getColor = () => {
    if (value < 30) return "text-route-fast";
    if (value > 70) return "text-route-safe";
    return "text-route-balanced";
  };

  return (
    <div className="p-4 rounded-xl bg-card border border-border">
      <div className="flex items-center justify-between mb-3">
        <span className="text-sm font-medium text-foreground">Route Preference</span>
        <motion.span
          key={getLabel()}
          initial={{ opacity: 0, y: -5 }}
          animate={{ opacity: 1, y: 0 }}
          className={`text-sm font-semibold ${getColor()}`}
        >
          {getLabel()}
        </motion.span>
      </div>

      <div className="relative">
        {/* Gradient track background */}
        <div className="absolute inset-x-0 top-1/2 -translate-y-1/2 h-2 rounded-full slider-safety-gradient opacity-30" />
        
        <Slider
          value={[value]}
          onValueChange={(v) => onChange(v[0])}
          min={0}
          max={100}
          step={1}
          className="relative z-10"
        />
      </div>

      <div className="flex items-center justify-between mt-3 text-xs text-muted-foreground">
        <div className="flex items-center gap-1">
          <Zap className="w-3 h-3 text-route-fast" />
          <span>Faster</span>
        </div>
        <div className="flex items-center gap-1">
          <Shield className="w-3 h-3 text-route-safe" />
          <span>Safer</span>
        </div>
      </div>
    </div>
  );
};

export default SafetySlider;
