"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import {
  Briefcase,
  MapPin,
  DollarSign,
  TrendingUp,
  Filter,
  Search,
  CheckCircle,
  Clock,
  Building2,
  ExternalLink,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

// Mock data - will be replaced with API data later
const mockJobs = [
  {
    id: 1,
    title: "Senior Software Engineer",
    company: "Tech Corp India",
    location: "Mumbai, Maharashtra",
    salary: "15-25 LPA",
    workType: "Hybrid",
    matchScore: 95,
    postedDate: "2 days ago",
    description: "Looking for an experienced software engineer with strong backend skills...",
    skills: ["Python", "FastAPI", "PostgreSQL", "Docker"],
    applied: false,
  },
  {
    id: 2,
    title: "Full Stack Developer",
    company: "Startup XYZ",
    location: "Bangalore, Karnataka",
    salary: "12-18 LPA",
    workType: "Remote",
    matchScore: 88,
    postedDate: "1 day ago",
    description: "Join our team to build scalable web applications...",
    skills: ["React", "Node.js", "MongoDB", "AWS"],
    applied: false,
  },
  {
    id: 3,
    title: "AI/ML Engineer",
    company: "DataSoft Solutions",
    location: "Pune, Maharashtra",
    salary: "18-30 LPA",
    workType: "On-site",
    matchScore: 82,
    postedDate: "3 days ago",
    description: "Work on cutting-edge AI projects using latest technologies...",
    skills: ["Python", "TensorFlow", "PyTorch", "NLP"],
    applied: true,
  },
  {
    id: 4,
    title: "DevOps Engineer",
    company: "Cloud Systems Ltd",
    location: "Hyderabad, Telangana",
    salary: "14-22 LPA",
    workType: "Hybrid",
    matchScore: 79,
    postedDate: "4 days ago",
    description: "Seeking DevOps expert to manage cloud infrastructure...",
    skills: ["AWS", "Kubernetes", "Docker", "CI/CD"],
    applied: false,
  },
  {
    id: 5,
    title: "Backend Developer",
    company: "WebTech Inc",
    location: "Mumbai, Maharashtra",
    salary: "10-16 LPA",
    workType: "Remote",
    matchScore: 75,
    postedDate: "5 days ago",
    description: "Build robust APIs and microservices architecture...",
    skills: ["Java", "Spring Boot", "MySQL", "Redis"],
    applied: false,
  },
  {
    id: 6,
    title: "Data Scientist",
    company: "Analytics Pro",
    location: "Delhi NCR",
    salary: "16-28 LPA",
    workType: "Hybrid",
    matchScore: 71,
    postedDate: "1 week ago",
    description: "Analyze large datasets and build predictive models...",
    skills: ["Python", "R", "Machine Learning", "SQL"],
    applied: true,
  },
];

export default function DashboardPage() {
  const router = useRouter();
  const [jobs, setJobs] = useState(mockJobs);
  const [searchTerm, setSearchTerm] = useState("");
  const [filterWorkType, setFilterWorkType] = useState("all");

  const handleApply = (jobId: number) => {
    setJobs(jobs.map(job => 
      job.id === jobId ? { ...job, applied: true } : job
    ));
    alert("Application submitted successfully!");
  };

  const filteredJobs = jobs.filter(job => {
    const matchesSearch = job.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         job.company.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesFilter = filterWorkType === "all" || job.workType.toLowerCase() === filterWorkType;
    return matchesSearch && matchesFilter;
  });

  const stats = {
    totalMatches: jobs.length,
    applied: jobs.filter(j => j.applied).length,
    pending: jobs.filter(j => !j.applied).length,
    avgMatchScore: Math.round(jobs.reduce((acc, j) => acc + j.matchScore, 0) / jobs.length),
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
                onClick={() => router.push("/applications")}
              >
                View Applications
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
          <h1 className="text-4xl font-bold text-white mb-2">Job Matches Dashboard</h1>
          <p className="text-gray-300 text-lg">AI-powered job recommendations based on your profile</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <Card className="bg-white/10 backdrop-blur-sm border-white/20">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-300 text-sm">Total Matches</p>
                  <p className="text-3xl font-bold text-white">{stats.totalMatches}</p>
                </div>
                <Briefcase className="w-10 h-10 text-purple-400" />
              </div>
            </CardContent>
          </Card>

          <Card className="bg-white/10 backdrop-blur-sm border-white/20">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-300 text-sm">Applied</p>
                  <p className="text-3xl font-bold text-green-400">{stats.applied}</p>
                </div>
                <CheckCircle className="w-10 h-10 text-green-400" />
              </div>
            </CardContent>
          </Card>

          <Card className="bg-white/10 backdrop-blur-sm border-white/20">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-300 text-sm">Pending</p>
                  <p className="text-3xl font-bold text-yellow-400">{stats.pending}</p>
                </div>
                <Clock className="w-10 h-10 text-yellow-400" />
              </div>
            </CardContent>
          </Card>

          <Card className="bg-white/10 backdrop-blur-sm border-white/20">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-300 text-sm">Avg Match</p>
                  <p className="text-3xl font-bold text-blue-400">{stats.avgMatchScore}%</p>
                </div>
                <TrendingUp className="w-10 h-10 text-blue-400" />
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Search and Filter */}
        <div className="flex flex-col md:flex-row gap-4 mb-8">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
            <Input
              type="text"
              placeholder="Search by job title or company..."
              className="pl-10 bg-white/10 border-white/20 text-white placeholder:text-gray-400"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
          <div className="flex gap-2">
            <Button
              variant={filterWorkType === "all" ? "default" : "outline"}
              className={filterWorkType === "all" ? "bg-purple-600 hover:bg-purple-700" : "border-purple-400/50 text-purple-300 hover:bg-purple-500/10"}
              onClick={() => setFilterWorkType("all")}
            >
              All
            </Button>
            <Button
              variant={filterWorkType === "remote" ? "default" : "outline"}
              className={filterWorkType === "remote" ? "bg-purple-600 hover:bg-purple-700" : "border-purple-400/50 text-purple-300 hover:bg-purple-500/10"}
              onClick={() => setFilterWorkType("remote")}
            >
              Remote
            </Button>
            <Button
              variant={filterWorkType === "hybrid" ? "default" : "outline"}
              className={filterWorkType === "hybrid" ? "bg-purple-600 hover:bg-purple-700" : "border-purple-400/50 text-purple-300 hover:bg-purple-500/10"}
              onClick={() => setFilterWorkType("hybrid")}
            >
              Hybrid
            </Button>
            <Button
              variant={filterWorkType === "on-site" ? "default" : "outline"}
              className={filterWorkType === "on-site" ? "bg-purple-600 hover:bg-purple-700" : "border-purple-400/50 text-purple-300 hover:bg-purple-500/10"}
              onClick={() => setFilterWorkType("on-site")}
            >
              On-site
            </Button>
          </div>
        </div>

        {/* Job Cards */}
        <div className="space-y-4">
          {filteredJobs.map((job) => (
            <Card key={job.id} className="bg-white/10 backdrop-blur-sm border-white/20 hover:border-purple-400/50 transition-all">
              <CardContent className="p-6">
                <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-4">
                  {/* Left Section */}
                  <div className="flex-1 space-y-3">
                    {/* Title and Company */}
                    <div>
                      <div className="flex items-start gap-3 mb-2">
                        <div className="w-12 h-12 bg-purple-600/20 rounded-lg flex items-center justify-center">
                          <Building2 className="w-6 h-6 text-purple-400" />
                        </div>
                        <div>
                          <h3 className="text-xl font-bold text-white mb-1">{job.title}</h3>
                          <p className="text-gray-300">{job.company}</p>
                        </div>
                      </div>
                    </div>

                    {/* Job Details */}
                    <div className="flex flex-wrap gap-4 text-sm text-gray-300">
                      <div className="flex items-center gap-1">
                        <MapPin className="w-4 h-4" />
                        <span>{job.location}</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <DollarSign className="w-4 h-4" />
                        <span>{job.salary}</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <Briefcase className="w-4 h-4" />
                        <span>{job.workType}</span>
                      </div>
                      <div className="flex items-center gap-1">
                        <Clock className="w-4 h-4" />
                        <span>{job.postedDate}</span>
                      </div>
                    </div>

                    {/* Description */}
                    <p className="text-gray-400 text-sm">{job.description}</p>

                    {/* Skills */}
                    <div className="flex flex-wrap gap-2">
                      {job.skills.map((skill, index) => (
                        <Badge key={index} variant="secondary" className="bg-purple-600/20 text-purple-300 border-purple-500/30">
                          {skill}
                        </Badge>
                      ))}
                    </div>
                  </div>

                  {/* Right Section */}
                  <div className="flex flex-col items-center gap-4 md:min-w-[140px]">
                    {/* Match Score */}
                    <div className="text-center">
                      <div className="relative w-20 h-20">
                        <svg className="transform -rotate-90 w-20 h-20">
                          <circle
                            cx="40"
                            cy="40"
                            r="32"
                            stroke="currentColor"
                            strokeWidth="6"
                            fill="transparent"
                            className="text-white/10"
                          />
                          <circle
                            cx="40"
                            cy="40"
                            r="32"
                            stroke="currentColor"
                            strokeWidth="6"
                            fill="transparent"
                            strokeDasharray={`${2 * Math.PI * 32}`}
                            strokeDashoffset={`${2 * Math.PI * 32 * (1 - job.matchScore / 100)}`}
                            className={`${
                              job.matchScore >= 80 ? "text-green-400" :
                              job.matchScore >= 60 ? "text-yellow-400" :
                              "text-red-400"
                            }`}
                            strokeLinecap="round"
                          />
                        </svg>
                        <div className="absolute top-0 left-0 w-full h-full flex items-center justify-center">
                          <span className="text-white font-bold text-lg">{job.matchScore}%</span>
                        </div>
                      </div>
                      <p className="text-gray-400 text-xs mt-1">Match Score</p>
                    </div>

                    {/* Action Buttons */}
                    <div className="flex flex-col gap-2 w-full">
                      {job.applied ? (
                        <Button
                          disabled
                          className="w-full bg-green-600/50 text-white cursor-not-allowed"
                        >
                          <CheckCircle className="w-4 h-4 mr-2" />
                          Applied
                        </Button>
                      ) : (
                        <Button
                          className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white"
                          onClick={() => handleApply(job.id)}
                        >
                          Apply Now
                        </Button>
                      )}
                      <Button
                        variant="outline"
                        className="w-full border-purple-400/50 text-purple-300 hover:bg-purple-500/10"
                      >
                        <ExternalLink className="w-4 h-4 mr-2" />
                        View
                      </Button>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* No Results */}
        {filteredJobs.length === 0 && (
          <div className="text-center py-12">
            <p className="text-gray-400 text-lg">No jobs match your search criteria</p>
          </div>
        )}
      </div>
    </div>
  );
}