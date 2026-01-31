"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import {
  Upload,
  FileText,
  Briefcase,
  MapPin,
  DollarSign,
  Laptop,
  ArrowRight,
  CheckCircle2,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function UploadPage() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [formData, setFormData] = useState({
    jobRole: "",
    location: "",
    minSalary: "",
    maxSalary: "",
    workType: "",
  });
  const [isUploading, setIsUploading] = useState(false);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      if (selectedFile.type === "application/pdf") {
        setFile(selectedFile);
      } else {
        alert("Please upload a PDF file");
      }
    }
  };

  const handleInputChange = (field: string, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!file) {
      alert("Please upload your resume");
      return;
    }

    if (!formData.jobRole || !formData.location || !formData.workType) {
      alert("Please fill in all required fields");
      return;
    }

    setIsUploading(true);

    // Simulate API call
    setTimeout(() => {
      setIsUploading(false);
      alert("Resume uploaded successfully! Redirecting to dashboard...");
      router.push("/dashboard");
    }, 2000);

    // TODO: Actual API call will be:
    // const formDataToSend = new FormData();
    // formDataToSend.append("resume", file);
    // formDataToSend.append("preferences", JSON.stringify(formData));
    // await axios.post(`${process.env.NEXT_PUBLIC_API_URL}/upload`, formDataToSend);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <nav className="border-b border-white/10 backdrop-blur-sm bg-white/5">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-2 cursor-pointer" onClick={() => router.push("/")}>
              <Briefcase className="w-8 h-8 text-purple-400" />
              <span className="text-xl font-bold text-white">JobAutomate AI</span>
            </div>
            <Button
              className="bg-purple-600 hover:bg-purple-700 text-white"
              onClick={() => router.push("/")}
            >
              Back to Home
            </Button>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Progress Steps */}
        <div className="mb-12">
          <div className="flex items-center justify-center space-x-4">
            <div className="flex items-center">
              <div className="flex items-center justify-center w-10 h-10 bg-purple-600 rounded-full text-white font-semibold">
                1
              </div>
              <span className="ml-2 text-white font-medium">Upload Resume</span>
            </div>
            <div className="w-16 h-0.5 bg-white/20"></div>
            <div className="flex items-center">
              <div className="flex items-center justify-center w-10 h-10 bg-white/10 rounded-full text-white/50 font-semibold">
                2
              </div>
              <span className="ml-2 text-white/50 font-medium">AI Analysis</span>
            </div>
            <div className="w-16 h-0.5 bg-white/20"></div>
            <div className="flex items-center">
              <div className="flex items-center justify-center w-10 h-10 bg-white/10 rounded-full text-white/50 font-semibold">
                3
              </div>
              <span className="ml-2 text-white/50 font-medium">Job Matching</span>
            </div>
          </div>
        </div>

        {/* Main Form Card */}
        <Card className="bg-white/10 backdrop-blur-sm border-white/20">
          <CardHeader>
            <CardTitle className="text-3xl font-bold text-white">
              Upload Your Resume
            </CardTitle>
            <CardDescription className="text-gray-300 text-lg">
              Let our AI agents analyze your profile and find the best job matches
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              {/* File Upload Section */}
              <div className="space-y-2">
                <Label htmlFor="resume" className="text-white text-lg">
                  Resume (PDF only) *
                </Label>
                <div
                  className="border-2 border-dashed border-white/30 rounded-lg p-8 text-center hover:border-purple-400 transition-colors cursor-pointer bg-white/5"
                  onClick={() => document.getElementById("resume")?.click()}
                >
                  {file ? (
                    <div className="flex items-center justify-center space-x-3">
                      <CheckCircle2 className="w-8 h-8 text-green-400" />
                      <div>
                        <p className="text-white font-medium">{file.name}</p>
                        <p className="text-gray-400 text-sm">
                          {(file.size / 1024).toFixed(2)} KB
                        </p>
                      </div>
                    </div>
                  ) : (
                    <div className="space-y-3">
                      <Upload className="w-12 h-12 text-purple-400 mx-auto" />
                      <div>
                        <p className="text-white font-medium">
                          Click to upload or drag and drop
                        </p>
                        <p className="text-gray-400 text-sm">PDF (Max 5MB)</p>
                      </div>
                    </div>
                  )}
                </div>
                <input
                  id="resume"
                  type="file"
                  accept=".pdf"
                  className="hidden"
                  onChange={handleFileChange}
                />
              </div>

              {/* Job Preferences */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Job Role */}
                <div className="space-y-2">
                  <Label htmlFor="jobRole" className="text-white flex items-center space-x-2">
                    <FileText className="w-4 h-4" />
                    <span>Desired Job Role *</span>
                  </Label>
                  <Input
                    id="jobRole"
                    type="text"
                    placeholder="e.g., Software Engineer, Data Scientist"
                    className="bg-white/10 border-white/20 text-white placeholder:text-gray-400"
                    value={formData.jobRole}
                    onChange={(e) => handleInputChange("jobRole", e.target.value)}
                  />
                </div>

                {/* Location */}
                <div className="space-y-2">
                  <Label htmlFor="location" className="text-white flex items-center space-x-2">
                    <MapPin className="w-4 h-4" />
                    <span>Preferred Location *</span>
                  </Label>
                  <Input
                    id="location"
                    type="text"
                    placeholder="e.g., Mumbai, Bangalore, Remote"
                    className="bg-white/10 border-white/20 text-white placeholder:text-gray-400"
                    value={formData.location}
                    onChange={(e) => handleInputChange("location", e.target.value)}
                  />
                </div>

                {/* Min Salary */}
                <div className="space-y-2">
                  <Label htmlFor="minSalary" className="text-white flex items-center space-x-2">
                    <DollarSign className="w-4 h-4" />
                    <span>Minimum Salary (LPA)</span>
                  </Label>
                  <Input
                    id="minSalary"
                    type="number"
                    placeholder="e.g., 5"
                    className="bg-white/10 border-white/20 text-white placeholder:text-gray-400"
                    value={formData.minSalary}
                    onChange={(e) => handleInputChange("minSalary", e.target.value)}
                  />
                </div>

                {/* Max Salary */}
                <div className="space-y-2">
                  <Label htmlFor="maxSalary" className="text-white flex items-center space-x-2">
                    <DollarSign className="w-4 h-4" />
                    <span>Maximum Salary (LPA)</span>
                  </Label>
                  <Input
                    id="maxSalary"
                    type="number"
                    placeholder="e.g., 15"
                    className="bg-white/10 border-white/20 text-white placeholder:text-gray-400"
                    value={formData.maxSalary}
                    onChange={(e) => handleInputChange("maxSalary", e.target.value)}
                  />
                </div>
              </div>

              {/* Work Type */}
              <div className="space-y-2">
                <Label htmlFor="workType" className="text-white flex items-center space-x-2">
                  <Laptop className="w-4 h-4" />
                  <span>Work Type *</span>
                </Label>
                <Select
                  value={formData.workType}
                  onValueChange={(value) => handleInputChange("workType", value)}
                >
                  <SelectTrigger className="bg-white/10 border-white/20 text-white">
                    <SelectValue placeholder="Select work type" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="remote">Remote</SelectItem>
                    <SelectItem value="onsite">On-site</SelectItem>
                    <SelectItem value="hybrid">Hybrid</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              {/* Submit Button */}
              <div className="pt-4">
                <Button
                  type="button"
                  onClick={handleSubmit}
                  className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white font-semibold py-6 text-lg"
                  disabled={isUploading}
                >
                  {isUploading ? (
                    <span className="flex items-center space-x-2">
                      <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                      <span>Processing...</span>
                    </span>
                  ) : (
                    <span className="flex items-center space-x-2">
                      <span>Start AI Analysis</span>
                      <ArrowRight className="w-5 h-5" />
                    </span>
                  )}
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Info Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
          <Card className="bg-white/5 backdrop-blur-sm border-white/10">
            <CardContent className="pt-6">
              <div className="text-center space-y-2">
                <div className="w-12 h-12 bg-purple-600/20 rounded-full flex items-center justify-center mx-auto">
                  <FileText className="w-6 h-6 text-purple-400" />
                </div>
                <h3 className="text-white font-semibold">Resume Parsing</h3>
                <p className="text-gray-400 text-sm">
                  AI extracts your skills and experience
                </p>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-white/5 backdrop-blur-sm border-white/10">
            <CardContent className="pt-6">
              <div className="text-center space-y-2">
                <div className="w-12 h-12 bg-pink-600/20 rounded-full flex items-center justify-center mx-auto">
                  <Briefcase className="w-6 h-6 text-pink-400" />
                </div>
                <h3 className="text-white font-semibold">Job Matching</h3>
                <p className="text-gray-400 text-sm">
                  Find the most relevant opportunities
                </p>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-white/5 backdrop-blur-sm border-white/10">
            <CardContent className="pt-6">
              <div className="text-center space-y-2">
                <div className="w-12 h-12 bg-blue-600/20 rounded-full flex items-center justify-center mx-auto">
                  <CheckCircle2 className="w-6 h-6 text-blue-400" />
                </div>
                <h3 className="text-white font-semibold">Auto Apply</h3>
                <p className="text-gray-400 text-sm">
                  Submit applications automatically
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}