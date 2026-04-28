import { Shield, Heart } from "lucide-react";
import { Link } from "react-router-dom";

const Footer = () => {
  return (
    <footer className="border-t border-border bg-card">
      <div className="container px-4 py-12">
        <div className="grid md:grid-cols-4 gap-8">
          {/* Brand */}
          <div className="md:col-span-2">
            <Link to="/" className="flex items-center gap-2 mb-4">
              <div className="w-10 h-10 rounded-xl bg-safe-gradient flex items-center justify-center">
                <Shield className="w-5 h-5 text-safe-foreground" />
              </div>
              <span className="text-xl font-bold">Safe Walk</span>
            </Link>
            <p className="text-muted-foreground text-sm max-w-sm mb-4">
              Making pedestrian navigation safer with intelligent routing that 
              considers lighting, public spaces, and real-time safety data.
            </p>
            <p className="text-xs text-muted-foreground">
              Default region: Mumbai/Thane, India. Configurable for other cities.
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <h4 className="font-semibold mb-4">Navigation</h4>
            <ul className="space-y-2 text-sm">
              <li>
                <Link to="/map" className="text-muted-foreground hover:text-foreground transition-colors">
                  Open Map
                </Link>
              </li>
              <li>
                <Link to="/" className="text-muted-foreground hover:text-foreground transition-colors">
                  How It Works
                </Link>
              </li>
              <li>
                <Link to="/" className="text-muted-foreground hover:text-foreground transition-colors">
                  Safety Features
                </Link>
              </li>
            </ul>
          </div>

          {/* Legal */}
          <div>
            <h4 className="font-semibold mb-4">Safety Notice</h4>
            <p className="text-xs text-muted-foreground leading-relaxed">
              Safety scores are estimates based on available data and do not 
              guarantee personal safety. Always stay aware of your surroundings 
              and trust your instincts.
            </p>
          </div>
        </div>

        <div className="border-t border-border mt-8 pt-8 flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-sm text-muted-foreground">
            © {new Date().getFullYear()} Safe Walk. All rights reserved.
          </p>
          <p className="text-sm text-muted-foreground flex items-center gap-1">
            Made with <Heart className="w-4 h-4 text-danger fill-danger" /> for pedestrian safety
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
