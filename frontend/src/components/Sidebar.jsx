
import React from "react";
import { NavLink } from "react-router-dom";
import { Sheet, SheetContent } from "./ui/sheet";
import { Home, BarChart2, Zap, Shield, Users, Bell, Settings, User, Newspaper, Briefcase, Bot, Key } from 'lucide-react';

const navItems = [
  { to: "/", icon: <Home />, label: "Dashboard" },
  { to: "/strategies", icon: <BarChart2 />, label: "Strategies" },
  { to: "/backtesting", icon: <Zap />, label: "Backtesting" },
  { to: "/risk-management", icon: <Shield />, label: "Risk Management" },
  { to: "/bots", icon: <Bot />, label: "Bots" },
  { to: "/brokers", icon: <Briefcase />, label: "Brokers" },
  { to: "/credentials", icon: <Key />, label: "Credenciais de Trading" },
  { to: "/news", icon: <Newspaper />, label: "News" },
  { to: "/alerts", icon: <Bell />, label: "Alerts" },
  { to: "/users", icon: <Users />, label: "Users" },
  { to: "/profile", icon: <User />, label: "Profile" },
  { to: "/settings", icon: <Settings />, label: "Settings" },
];

const Sidebar = ({ isOpe  const NavContent = (
    <>
      <div className="p-4 text-2xl font-bold border-b border-gray-700 text-blue-400">RoboTrader20Z</div>
      <nav className="mt-10 flex-1 space-y-2 p-4">
        {navItems.map((item) => (
          <NavLink
            key={item.label}
            to={item.to}
            onClick={toggleSidebar}
            className={({ isActive }) =>
              `flex items-center py-2.5 px-4 rounded-lg transition duration-200 ${isActive ? "bg-blue-600 text-white shadow-lg" : "hover:bg-gray-700 text-gray-300"}`
            }
          >
            {React.cloneElement(item.icon, { className: "h-5 w-5" })}
            <span className="ml-3">{item.label}</span>
          </NavLink>
        ))}
      </nav>
    </>
  );

  return (
    <>
      {/* Sidebar para Desktop */}
      <div className="hidden lg:flex w-64 h-screen bg-gray-900 text-white flex-col fixed top-0 left-0 z-30">
        {NavContent}
      </div>

      {/* Sidebar para Mobile (Sheet) */}
      <Sheet open={isOpen} onOpenChange={toggleSidebar}>
        <SheetContent side="left" className="w-64 bg-gray-900 text-white p-0 border-r border-gray-700">
          {NavContent}
        </SheetContent>
      </Sheet>
    </>
  );
};;

export default Sidebar;


