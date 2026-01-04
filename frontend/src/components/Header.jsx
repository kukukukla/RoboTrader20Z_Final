import { useAuth } from "../contexts/AuthContext";
import { Menu, LogOut, Bell } from "lucide-react";
import { Button } from "./ui/button";
import { Avatar, AvatarFallback, AvatarImage } from "./ui/avatar";

const Header = ({ toggleSidebar }) => {
  const { user, logout } = useAuth();

  return (
    <header className="flex items-center justify-between p-4 bg-gray-800 border-b border-gray-700 text-white">
      <div className="flex items-center space-x-4">
        <Button variant="ghost" size="icon" className="lg:hidden" onClick={toggleSidebar}>
          <Menu className="h-6 w-6" />
        </Button>
        <h1 className="text-xl font-bold text-blue-400">RoboTrader20Z</h1>
      </div>
      <div className="flex items-center space-x-4">
        <Button variant="ghost" size="icon" title="Notificações">
          <Bell className="h-5 w-5 text-yellow-400" />
        </Button>
        <Avatar>
          <AvatarImage src={`https://api.dicebear.com/7.x/initials/svg?seed=${user?.username || 'RT'}`} alt="@user" />
          <AvatarFallback className="bg-blue-600 text-white">{user?.username ? user.username.substring(0, 2).toUpperCase() : 'RT'}</AvatarFallback>
        </Avatar>
        <Button variant="ghost" size="icon" onClick={logout} title="Sair">
          <LogOut className="h-5 w-5 text-red-400" />
        </Button>
      </div>
    </header>
  );
};

export default Header;

