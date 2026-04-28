import { motion } from "framer-motion";
import { 
  Lightbulb, 
  Users, 
  Clock, 
  MessageSquare, 
  Share2, 
  Shield,
  MapPin,
  Bell
} from "lucide-react";

const features = [
  {
    icon: Lightbulb,
    title: "Smart Lighting Analysis",
    description: "Routes prioritize well-lit streets and avoid dark, isolated areas especially at night.",
    color: "text-caution",
    bgColor: "bg-caution/10",
  },
  {
    icon: Users,
    title: "Public Space Proximity",
    description: "Stay near busy areas, shops, stations, and police posts for added security.",
    color: "text-safe",
    bgColor: "bg-safe/10",
  },
  {
    icon: Clock,
    title: "Time-Aware Routing",
    description: "Safety scores adapt to time of day—stricter at night, relaxed during busy hours.",
    color: "text-route-balanced",
    bgColor: "bg-route-balanced/10",
  },
  {
    icon: MessageSquare,
    title: "AI Chat Assistant",
    description: "Ask questions, report issues, or get route explanations through natural conversation.",
    color: "text-route-fast",
    bgColor: "bg-route-fast/10",
  },
  {
    icon: Share2,
    title: "Journey Sharing",
    description: "Share your live location with trusted contacts during walks for peace of mind.",
    color: "text-primary",
    bgColor: "bg-primary/10",
  },
  {
    icon: Bell,
    title: "Community Feedback",
    description: "Crowdsourced safety reports help keep route data accurate and up-to-date.",
    color: "text-danger",
    bgColor: "bg-danger/10",
  },
];

const Features = () => {
  return (
    <section className="py-24 bg-muted/30">
      <div className="container px-4">
        {/* Section header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5 }}
          className="text-center max-w-2xl mx-auto mb-16"
        >
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary/10 border border-primary/20 text-primary text-sm font-medium mb-6">
            <Shield className="w-4 h-4" />
            <span>Safety Features</span>
          </div>
          <h2 className="text-3xl sm:text-4xl font-bold mb-4 text-foreground">
            Comprehensive Safety Analysis
          </h2>
          <p className="text-muted-foreground">
            Every route recommendation is backed by multiple data sources and 
            intelligent algorithms designed to keep you safe.
          </p>
        </motion.div>

        {/* Features grid */}
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
              className="group"
            >
              <div className="h-full p-6 rounded-2xl bg-card border border-border/50 hover:border-primary/30 transition-all duration-300 hover:shadow-lg card-hover">
                <div className={`w-12 h-12 rounded-xl ${feature.bgColor} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                  <feature.icon className={`w-6 h-6 ${feature.color}`} />
                </div>
                <h3 className="text-lg font-semibold mb-2 text-foreground">{feature.title}</h3>
                <p className="text-muted-foreground text-sm leading-relaxed">
                  {feature.description}
                </p>
              </div>
            </motion.div>
          ))}
        </div>

        {/* How it works */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5, delay: 0.3 }}
          className="mt-24"
        >
          <h3 className="text-2xl font-bold text-center mb-12 text-foreground">How Safe Walk Works</h3>
          <div className="grid md:grid-cols-4 gap-8">
            {[
              { step: "1", title: "Enter Destination", desc: "Search or tap your destination on the map", icon: MapPin },
              { step: "2", title: "Set Preference", desc: "Slide between prioritizing safety or speed", icon: Shield },
              { step: "3", title: "Compare Routes", desc: "View safest and fastest options with scores", icon: Clock },
              { step: "4", title: "Walk Confidently", desc: "Follow the route with real-time guidance", icon: Users },
            ].map((item, index) => (
              <div key={index} className="relative text-center">
                {index < 3 && (
                  <div className="hidden md:block absolute top-8 left-[60%] w-[80%] h-0.5 bg-gradient-to-r from-safe/50 to-transparent" />
                )}
                <div className="w-16 h-16 rounded-full bg-safe/10 border-2 border-safe flex items-center justify-center mx-auto mb-4">
                  <span className="text-2xl font-bold text-safe">{item.step}</span>
                </div>
                <h4 className="font-semibold mb-2 text-foreground">{item.title}</h4>
                <p className="text-sm text-muted-foreground">{item.desc}</p>
              </div>
            ))}
          </div>
        </motion.div>
      </div>
    </section>
  );
};

export default Features;
