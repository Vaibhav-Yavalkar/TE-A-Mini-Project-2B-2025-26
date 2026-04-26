// pages/Citizen/CitizenFeedPage.jsx
import AppBackground from "../../components/AppBackground";
import Navbar        from "../../components/Navbar";
import IssueFeed     from "../../components/IssueFeed";
import { useAuth }   from "../../hooks/useAuth";

export default function CitizenFeedPage() {
  const { user, role } = useAuth();

  return (
    <AppBackground>
      <div className="flex h-screen overflow-hidden text-white font-sans">
        <Navbar role={role} user={user} />
        <IssueFeed
          role={role}
          currentUsername={user?.username}
          isEditable={false}
          showReportBtn={true}
        />
      </div>
    </AppBackground>
  );
}