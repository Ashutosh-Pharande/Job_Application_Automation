"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import {
  Briefcase,
  Building2,
  Calendar,
  Clock,
  CheckCircle2,
  XCircle,
  AlertCircle,
  Mail,
  Phone,
  ExternalLink,
  Filter,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";

// Mock application data - will be replaced with API data later
const mockApplications = [
  {
    id: 1,
    jobTitle: "Senior Software Engineer",
    company: "Tech Corp India",
    appliedDate: "2024-10-28",
    status: "interview_scheduled",
    statusText: "Interview Scheduled",
    location: "Mumbai, Maharashtra",
    salary: "15-25 LPA",
    interviewDate: "2024-11-05",
    notes: "Technical interview scheduled with the engineering team",
    lastUpdate: "2024-10-30",
  },
  {
    id: 2,
    jobTitle: "Full Stack Developer",
    company: "Startup XYZ",
    appliedDate: "2024-10-27",
    status: "in_review",
    statusText: "In Review",
    location: "Bangalore, Karnataka",
    salary: "12-18 LPA",
    interviewDate: null,
    notes: "Application under review by HR team",
    lastUpdate: "2024-10-29",
  },
  {
    id: 3,
    jobTitle: "AI/ML Engineer",
    company: "DataSoft Solutions",
    appliedDate: "2024-10-26",
    status: "applied",
    statusText: "Applied",
    location: "Pune, Maharashtra",
    salary: "18-30 LPA",
    interviewDate: null,
    notes: "Application submitted successfully",
    lastUpdate: "2024-10-26",
  },
  {
    id: 4,
    jobTitle: "DevOps Engineer",
    company: "Cloud Systems Ltd",
    appliedDate: "2024-10-25",
    status: "rejected",
    statusText: "Rejected",
    location: "Hyderabad, Telangana",
    salary: "14-22 LPA",
    interviewDate: null,
    notes: "Position filled with another candidate",
    lastUpdate: "2024-10-29",
  },
  {
    id: 5,
    jobTitle: "Backend Developer",
    company: "WebTech Inc",
    appliedDate: "2024-10-24",
    status: "in_review",
    statusText: "In Review",
    location: "Mumbai, Maharashtra",
    salary: "10-16 LPA",
    interviewDate: null,
    notes: "Resume shortlisted for initial screening",
    lastUpdate: "2024-10-28",
  },
  {
    id: 6,
    jobTitle: "Data Scientist",
    company: "Analytics Pro",
    appliedDate: "2024-10-23",
    status: "accepted",
    statusText: "Offer Received",
    location: "Delhi NCR",
    salary: "16-28 LPA",
    interviewDate: null,
    notes: "Offer letter received. Waiting for your response",
    lastUpdate: "2024-10-30",
  },
];

export default function ApplicationsPage() {
  const router = useRouter();
  const [applications, setApplications] = useState(mockApplications);
  const [filterStatus, setFilterStatus] = useState("all");

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "applied":
        return <Clock className="w-5 h-5 text-blue-400" />;
      case "in_review":
        return <AlertCircle className="w-5 h-5 text-yellow-400" />;
      case "interview_scheduled":
        return <Calendar className="w-5 h-5 text-purple-400" />;
      case "rejected":
        return <XCircle className="w-5 h-5 text-red-400" />;
      case "accepted":
        return <CheckCircle2 className="w-5 h-5 text-green-400" />;
      default:
        return <Clock className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case "applied":
        return "bg-blue-600/20 text-blue-300 border-blue-500/30";
      case "in_review":
        return "bg-yellow-600/20 text-yellow-300 border-yellow-500/30";
      case "interview_scheduled":
        return "bg-purple-600/20 text-purple-300 border-purple-500/30";
      case "rejected":
        return "bg-red-600/20 text-red-300 border-red-500/30";
      case "accepted":
        return "bg-green-600/20 text-green-300 border-green-500/30";
      default:
        return "bg-gray-600/20 text-gray-300 border-gray-500/30";
    }
  };

  const filteredApplications = filterStatus === "all" 
    ? applications 
    : applications.filter(app => app.status === filterStatus);

  const stats = {
    total: applications.length,
    applied: applications.filter(a => a.status === "applied").length,
    inReview: applications.filter(a => a.status === "in_review").length,
    interviews: applications.filter(a => a.status === "interview_scheduled").length,
    rejected: applications.filter(a => a.status === "rejected").length,
    accepted: applications.filter(a => a.status === "accepted").length,
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <nav className="border-b border-white/10 backdrop-blur-sm bg-white/5 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-2 cursor-pointer" onClick={() => router.push("/")}>
              <Briefcase className="w-8 h-8 text-purple-400" />
              <span className="text-xl font-bold text-white">JobAutomate AI</span>
            </div>
            <div className="flex items-center space-x-4">
              <Button
                className="bg-purple-600 hover:bg-purple-700 text-white"
                onClick={() => router.push("/dashboard")}
              >
                Dashboard
              </Button>
              <Button
                className="bg-purple-600 hover:bg-purple-700 text-white"
                onClick={() => router.push("/")}
              >
                Home
              </Button>
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Page Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">Application Tracker</h1>
          <p className="text-gray-300 text-lg">Monitor your job applications and their status</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-2 md:grid-cols-6 gap-4 mb-8">
          <Card className="bg-white/10 backdrop-blur-sm border-white/20">
            <CardContent className="pt-6">
              <div className="text-center">
                <p className="text-gray-300 text-sm mb-1">Total</p>
                <p className="text-3xl font-bold text-white">{stats.total}</p>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-white/10 backdrop-blur-sm border-white/20">
            <CardContent className="pt-6">
              <div className="text-center">
                <p className="text-gray-300 text-sm mb-1">Applied</p>
                <p className="text-3xl font-bold text-blue-400">{stats.applied}</p>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-white/10 backdrop-blur-sm border-white/20">
            <CardContent className="pt-6">
              <div className="text-center">
                <p className="text-gray-300 text-sm mb-1">In Review</p>
                <p className="text-3xl font-bold text-yellow-400">{stats.inReview}</p>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-white/10 backdrop-blur-sm border-white/20">
            <CardContent className="pt-6">
              <div className="text-center">
                <p className="text-gray-300 text-sm mb-1">Interviews</p>
                <p className="text-3xl font-bold text-purple-400">{stats.interviews}</p>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-white/10 backdrop-blur-sm border-white/20">
            <CardContent className="pt-6">
              <div className="text-center">
                <p className="text-gray-300 text-sm mb-1">Rejected</p>
                <p className="text-3xl font-bold text-red-400">{stats.rejected}</p>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-white/10 backdrop-blur-sm border-white/20">
            <CardContent className="pt-6">
              <div className="text-center">
                <p className="text-gray-300 text-sm mb-1">Offers</p>
                <p className="text-3xl font-bold text-green-400">{stats.accepted}</p>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap gap-2 mb-6">
          <Button
            variant={filterStatus === "all" ? "default" : "outline"}
            className={filterStatus === "all" ? "bg-purple-600 hover:bg-purple-700" : "border-purple-400/50 text-purple-300 hover:bg-purple-500/10"}
            onClick={() => setFilterStatus("all")}
          >
            All Applications
          </Button>
          <Button
            variant={filterStatus === "applied" ? "default" : "outline"}
            className={filterStatus === "applied" ? "bg-purple-600 hover:bg-purple-700" : "border-purple-400/50 text-purple-300 hover:bg-purple-500/10"}
            onClick={() => setFilterStatus("applied")}
          >
            Applied
          </Button>
          <Button
            variant={filterStatus === "in_review" ? "default" : "outline"}
            className={filterStatus === "in_review" ? "bg-purple-600 hover:bg-purple-700" : "border-purple-400/50 text-purple-300 hover:bg-purple-500/10"}
            onClick={() => setFilterStatus("in_review")}
          >
            In Review
          </Button>
          <Button
            variant={filterStatus === "interview_scheduled" ? "default" : "outline"}
            className={filterStatus === "interview_scheduled" ? "bg-purple-600 hover:bg-purple-700" : "border-purple-400/50 text-purple-300 hover:bg-purple-500/10"}
            onClick={() => setFilterStatus("interview_scheduled")}
          >
            Interviews
          </Button>
          <Button
            variant={filterStatus === "rejected" ? "default" : "outline"}
            className={filterStatus === "rejected" ? "bg-purple-600 hover:bg-purple-700" : "border-purple-400/50 text-purple-300 hover:bg-purple-500/10"}
            onClick={() => setFilterStatus("rejected")}
          >
            Rejected
          </Button>
          <Button
            variant={filterStatus === "accepted" ? "default" : "outline"}
            className={filterStatus === "accepted" ? "bg-purple-600 hover:bg-purple-700" : "border-purple-400/50 text-purple-300 hover:bg-purple-500/10"}
            onClick={() => setFilterStatus("accepted")}
          >
            Offers
          </Button>
        </div>

        {/* Applications Table */}
        <Card className="bg-white/10 backdrop-blur-sm border-white/20">
          <CardHeader>
            <CardTitle className="text-2xl font-bold text-white">Your Applications</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow className="border-white/10 hover:bg-white/5">
                    <TableHead className="text-gray-300">Job Title</TableHead>
                    <TableHead className="text-gray-300">Company</TableHead>
                    <TableHead className="text-gray-300">Applied Date</TableHead>
                    <TableHead className="text-gray-300">Status</TableHead>
                    <TableHead className="text-gray-300">Last Update</TableHead>
                    <TableHead className="text-gray-300">Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredApplications.map((app) => (
                    <TableRow key={app.id} className="border-white/10 hover:bg-white/5">
                      <TableCell>
                        <div>
                          <p className="text-white font-medium">{app.jobTitle}</p>
                          <p className="text-gray-400 text-sm">{app.location}</p>
                        </div>
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center gap-2">
                          <div className="w-8 h-8 bg-purple-600/20 rounded flex items-center justify-center">
                            <Building2 className="w-4 h-4 text-purple-400" />
                          </div>
                          <span className="text-white">{app.company}</span>
                        </div>
                      </TableCell>
                      <TableCell className="text-gray-300">
                        {app.appliedDate}
                      </TableCell>
                      <TableCell>
                        <Badge variant="secondary" className={getStatusColor(app.status)}>
                          <span className="flex items-center gap-1">
                            {getStatusIcon(app.status)}
                            {app.statusText}
                          </span>
                        </Badge>
                      </TableCell>
                      <TableCell className="text-gray-300">
                        {app.lastUpdate}
                      </TableCell>
                      <TableCell>
                        <Button
                          variant="outline"
                          size="sm"
                          className="border-purple-400/50 text-purple-300 hover:bg-purple-500/10"
                        >
                          <ExternalLink className="w-4 h-4 mr-1" />
                          View
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>

            {filteredApplications.length === 0 && (
              <div className="text-center py-12">
                <p className="text-gray-400 text-lg">No applications found for this filter</p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Detailed Cards View (Mobile Friendly) */}
        <div className="md:hidden space-y-4 mt-6">
          {filteredApplications.map((app) => (
            <Card key={app.id} className="bg-white/10 backdrop-blur-sm border-white/20">
              <CardContent className="p-4 space-y-3">
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="text-white font-semibold">{app.jobTitle}</h3>
                    <p className="text-gray-300 text-sm">{app.company}</p>
                  </div>
                  <Badge variant="secondary" className={getStatusColor(app.status)}>
                    {getStatusIcon(app.status)}
                  </Badge>
                </div>
                
                <div className="space-y-2 text-sm">
                  <div className="flex items-center gap-2 text-gray-400">
                    <Calendar className="w-4 h-4" />
                    <span>Applied: {app.appliedDate}</span>
                  </div>
                  <div className="flex items-center gap-2 text-gray-400">
                    <Clock className="w-4 h-4" />
                    <span>Updated: {app.lastUpdate}</span>
                  </div>
                </div>

                <p className="text-gray-400 text-sm">{app.notes}</p>

                <Button
                  variant="outline"
                  size="sm"
                  className="w-full border-purple-400/50 text-purple-300 hover:bg-purple-500/10"
                >
                  <ExternalLink className="w-4 h-4 mr-2" />
                  View Details
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
}