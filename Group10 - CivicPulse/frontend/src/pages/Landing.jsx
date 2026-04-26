import { Activity, Brain, Target, Radio, Sparkles, ArrowRight } from "lucide-react";
import AppBackground from "../components/AppBackground";
import GradientButton from "../components/GradientButton";

export default function Landing() {
  return (
    <AppBackground>
      <div className="min-h-screen text-white font-sans relative">
        <div className="relative z-10 max-w-6xl mx-auto px-6 py-32 text-center space-y-8">
          {/* Logo + Title */}
          <div className="flex justify-center items-center gap-3 animate-fade-in-up">
            <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center shadow-lg">
              <Activity className="w-7 h-7 text-white" />
            </div>
            <h1 className="text-5xl md:text-7xl font-bold tracking-tight bg-gradient-to-r from-blue-400 via-purple-400 to-cyan-400 bg-clip-text text-transparent">
              CivicPulse
            </h1>
          </div>
          {/* Subtitle */}
          <p className="text-xl md:text-2xl text-slate-300 font-light animate-fade-in-up delay-100">
            Empowering Cities Through Intelligence
          </p>
          {/* Description */}
          <p className="text-slate-400 max-w-2xl mx-auto animate-fade-in-up delay-200">
            Report issues. Track progress. Connect citizens and authorities
            through a smarter urban management system.
          </p>
          {/* CTA Buttons */}
          <div className="flex justify-center gap-6 pt-6 animate-fade-in-up delay-300">
              <GradientButton to="/login" variant="default" size="lg">
                <Sparkles className="w-5 h-5" />
                Join CivicPulse
                <ArrowRight className="w-5 h-5 group-hover:translate-x-2 transition-transform" />
              </GradientButton>
          </div>
        </div>
        {/* Features Section */}
        <div className="relative z-10 max-w-6xl mx-auto px-6 pb-24 grid grid-cols-1 md:grid-cols-3 gap-8">
          {[
            { icon: Radio, title: "Monitor", desc: "Track real-time civic issues across your city." },
            { icon: Brain, title: "Analyze", desc: "AI-powered classification for faster resolution." },
            { icon: Target, title: "Resolve", desc: "Direct routing to the correct authority." }
          ].map((feature, idx) => (
            <div
              key={idx}
              className="bg-slate-900/50 border border-slate-800 rounded-2xl p-8 hover:bg-slate-800/50 transition transform hover:-translate-y-2 duration-300 animate-fade-in-up"
              style={{ animationDelay: `${0.4 + idx * 0.1}s` }}
            >
              <div className="w-12 h-12 rounded-xl bg-blue-500/10 flex items-center justify-center mb-4">
                <feature.icon className="w-6 h-6 text-blue-400" />
              </div>
              <h3 className="text-xl font-semibold mb-2">{feature.title}</h3>
              <p className="text-slate-400 text-sm">{feature.desc}</p>
            </div>
          ))}
        </div>
        {/* Footer */}
        <footer className="relative z-10 border-t border-slate-800 bg-slate-950/80 backdrop-blur-xl mt-24">
          <div className="max-w-7xl mx-auto px-8 py-20">
            {/* Top Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-16">
              {/* Brand */}
              <div className="space-y-4">
                <h2 className="text-2xl font-bold">CivicPulse</h2>
                <p className="text-slate-400 leading-relaxed">
                  Empowering smarter cities through AI-driven civic intelligence.
                </p>
              </div>
              {/* About */}
              <div className="space-y-4">
                <h3 className="text-base font-semibold uppercase tracking-widest text-slate-300">
                  About
                </h3>
                <ul className="space-y-3 text-slate-400">
                  <li className="hover:text-white transition cursor-pointer">Our Mission</li>
                  <li className="hover:text-white transition cursor-pointer">How It Works</li>
                  <li className="hover:text-white transition cursor-pointer">Team</li>
                </ul>
              </div>
              {/* Contact */}
              <div className="space-y-4">
                <h3 className="text-base font-semibold uppercase tracking-widest text-slate-300">
                  Contact
                </h3>
                <ul className="space-y-3 text-slate-400">
                  <li>Email: support@civicpulse</li>
                  <li>Phone: +91 98XXX XXX10</li>
                  <li className="hover:text-white transition cursor-pointer">Report an Issue</li>
                </ul>
              </div>
              {/* Legal */}
              <div className="space-y-4">
                <h3 className="text-base font-semibold uppercase tracking-widest text-slate-300">
                  Legal
                </h3>
                <ul className="space-y-3 text-slate-400">
                  <li className="hover:text-white transition cursor-pointer">Privacy Policy</li>
                  <li className="hover:text-white transition cursor-pointer">Terms of Service</li>
                  <li className="hover:text-white transition cursor-pointer">Security</li>
                </ul>
              </div>
            </div>
            {/* Bottom Bar */}
            <div className="mt-16 pt-8 border-t border-slate-800 text-center text-slate-500 text-sm">
              © {new Date().getFullYear()} CivicPulse. All rights reserved.
            </div>
          </div>
        </footer>
      </div>
    </AppBackground>
  );
}
