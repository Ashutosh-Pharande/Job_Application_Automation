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
  Building2,
  Globe,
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

// ============================================================================
// DOMAIN & ROLE DATA
// ============================================================================
const DOMAINS_AND_ROLES = {
  "Technology & IT": [
    "Software Developer",
    "Frontend Developer",
    "Backend Developer",
    "Full Stack Developer",
    "Mobile App Developer",
    "Data Scientist",
    "Data Analyst",
    "Machine Learning Engineer",
    "AI Engineer",
    "DevOps Engineer",
    "Cloud Engineer",
    "Cybersecurity Analyst",
    "QA Engineer / Tester",
    "Database Administrator",
    "System Administrator",
    "Network Engineer",
    "UI/UX Designer",
    "Technical Support Engineer",
    "IT Manager",
    "Other (IT)",
  ],
  "Business & Management": [
    "Business Analyst",
    "Management Consultant",
    "Project Manager",
    "Product Manager",
    "Operations Manager",
    "Business Development Manager",
    "Strategy Manager",
    "General Manager",
    "CEO / COO / CTO",
    "Entrepreneur",
    "Other (Business)",
  ],
  "Finance & Accounting": [
    "Accountant",
    "Financial Analyst",
    "Investment Banker",
    "Financial Planner",
    "Auditor",
    "Tax Consultant",
    "Portfolio Manager",
    "Risk Analyst",
    "Chartered Accountant (CA)",
    "Finance Manager",
    "Treasury Analyst",
    "Other (Finance)",
  ],
  "Marketing & Sales": [
    "Marketing Manager",
    "Digital Marketing Specialist",
    "SEO Specialist",
    "Content Marketing Manager",
    "Social Media Manager",
    "Brand Manager",
    "Sales Executive",
    "Business Development Executive",
    "Account Manager",
    "Marketing Analyst",
    "Growth Hacker",
    "Public Relations Manager",
    "Other (Marketing/Sales)",
  ],
  "Healthcare & Medical": [
    "Doctor / Physician",
    "Surgeon",
    "Nurse",
    "Pharmacist",
    "Physiotherapist",
    "Medical Lab Technician",
    "Radiologist",
    "Dentist",
    "Healthcare Administrator",
    "Medical Representative",
    "Clinical Research Associate",
    "Nutritionist / Dietitian",
    "Other (Healthcare)",
  ],
  "Education & Teaching": [
    "Teacher / Educator",
    "Professor / Lecturer",
    "Academic Coordinator",
    "Educational Counselor",
    "School Principal",
    "Curriculum Developer",
    "E-learning Specialist",
    "Corporate Trainer",
    "Subject Matter Expert",
    "Research Scholar",
    "Other (Education)",
  ],
  "Engineering (Non-IT)": [
    "Mechanical Engineer",
    "Civil Engineer",
    "Electrical Engineer",
    "Electronics Engineer",
    "Chemical Engineer",
    "Aerospace Engineer",
    "Automobile Engineer",
    "Production Engineer",
    "Quality Engineer",
    "Safety Engineer",
    "Project Engineer",
    "R&D Engineer",
    "Other (Engineering)",
  ],
  "Design & Creative": [
    "Graphic Designer",
    "UI/UX Designer",
    "Product Designer",
    "Interior Designer",
    "Fashion Designer",
    "Animator",
    "Video Editor",
    "3D Artist",
    "Illustrator",
    "Creative Director",
    "Art Director",
    "Other (Design)",
  ],
  "Human Resources": [
    "HR Manager",
    "Recruiter / Talent Acquisition",
    "HR Business Partner",
    "Training & Development Manager",
    "Compensation & Benefits Analyst",
    "Employee Relations Manager",
    "HR Generalist",
    "Payroll Specialist",
    "Other (HR)",
  ],
  "Law & Legal": [
    "Lawyer / Advocate",
    "Corporate Lawyer",
    "Legal Advisor",
    "Legal Analyst",
    "Compliance Officer",
    "Contract Manager",
    "Patent Attorney",
    "Paralegal",
    "Other (Legal)",
  ],
  "Operations & Logistics": [
    "Operations Manager",
    "Supply Chain Manager",
    "Logistics Coordinator",
    "Warehouse Manager",
    "Procurement Manager",
    "Inventory Manager",
    "Quality Assurance Manager",
    "Process Improvement Manager",
    "Other (Operations)",
  ],
  "Customer Service & Support": [
    "Customer Service Representative",
    "Customer Success Manager",
    "Technical Support Specialist",
    "Call Center Agent",
    "Help Desk Analyst",
    "Client Relationship Manager",
    "Other (Customer Service)",
  ],
  "Media & Communication": [
    "Journalist",
    "Content Writer",
    "Copywriter",
    "Editor",
    "Public Relations Officer",
    "Communication Manager",
    "Broadcaster",
    "Social Media Coordinator",
    "Other (Media)",
  ],
  "Arts & Entertainment": [
    "Actor / Actress",
    "Musician",
    "Director",
    "Producer",
    "Choreographer",
    "Photographer",
    "Event Manager",
    "Artist",
    "Other (Arts)",
  ],
  "Science & Research": [
    "Research Scientist",
    "Lab Technician",
    "Biotechnologist",
    "Microbiologist",
    "Chemist",
    "Physicist",
    "Environmental Scientist",
    "Data Researcher",
    "Other (Science)",
  ],
  "Hospitality & Tourism": [
    "Hotel Manager",
    "Chef / Cook",
    "Travel Consultant",
    "Event Coordinator",
    "Front Desk Executive",
    "Restaurant Manager",
    "Tour Guide",
    "Other (Hospitality)",
  ],
  "Real Estate & Construction": [
    "Real Estate Agent",
    "Property Manager",
    "Construction Manager",
    "Site Engineer",
    "Architect",
    "Urban Planner",
    "Other (Real Estate)",
  ],
  "Retail & E-commerce": [
    "Store Manager",
    "Retail Sales Associate",
    "E-commerce Manager",
    "Category Manager",
    "Merchandiser",
    "Inventory Analyst",
    "Other (Retail)",
  ],
  "Banking & Insurance": [
    "Bank Manager",
    "Loan Officer",
    "Investment Advisor",
    "Insurance Agent",
    "Underwriter",
    "Claims Adjuster",
    "Other (Banking/Insurance)",
  ],
  "Government & Public Sector": [
    "IAS Officer",
    "IPS Officer",
    "Public Administrator",
    "Policy Analyst",
    "Government Officer",
    "Other (Government)",
  ],
  "Other": [
    "Freelancer",
    "Consultant",
    "Contractor",
    "Intern",
    "Other Role",
  ],
};

// ============================================================================
// GLOBAL LOCATIONS - COUNTRY → CITY (All-Sector Cities)
// ============================================================================
const GLOBAL_LOCATIONS = {
  "Remote/Flexible": [
    "Remote",
    "Willing to Relocate Anywhere",
  ],
  
  "India": [
    // Metro Cities (All sectors)
    "Mumbai, India",
    "Delhi / NCR, India",
    "Bangalore, India",
    "Hyderabad, India",
    "Chennai, India",
    "Kolkata, India",
    "Pune, India",
    "Ahmedabad, India",
    
    // State Capitals & Major Cities (Government, Education, Healthcare, Finance)
    "Jaipur, India",
    "Lucknow, India",
    "Chandigarh, India",
    "Bhubaneswar, India",
    "Thiruvananthapuram, India",
    "Kochi, India",
    "Indore, India",
    "Nagpur, India",
    "Patna, India",
    "Ranchi, India",
    "Bhopal, India",
    "Coimbatore, India",
    "Vadodara, India",
    "Surat, India",
    "Visakhapatnam, India",
    "Guwahati, India",
    "Noida, India",
    "Gurugram, India",
    "Mysore, India",
    "Mangalore, India",
    "Pan India",
  ],
  
  "United States": [
    // Major Metro Areas (Diverse economies - Finance, Healthcare, Education, Manufacturing, Government)
    "New York, United States",
    "Los Angeles, United States",
    "Chicago, United States",
    "Houston, United States",
    "Washington DC, United States",
    "Boston, United States",
    "Philadelphia, United States",
    "Atlanta, United States",
    "Dallas, United States",
    "Miami, United States",
    "Detroit, United States",
    "Minneapolis, United States",
    "Denver, United States",
    "San Francisco, United States",
    "Seattle, United States",
    "Phoenix, United States",
    "San Diego, United States",
    "Portland, United States",
    "Austin, United States",
    "Charlotte, United States",
    "Columbus, United States",
    "Indianapolis, United States",
    "Nashville, United States",
    "Baltimore, United States",
    "Milwaukee, United States",
    "Kansas City, United States",
    "Las Vegas, United States",
    "St. Louis, United States",
    "Tampa, United States",
    "Cleveland, United States",
  ],
  
  "United Kingdom": [
    "London, United Kingdom",
    "Manchester, United Kingdom",
    "Birmingham, United Kingdom",
    "Edinburgh, United Kingdom",
    "Glasgow, United Kingdom",
    "Bristol, United Kingdom",
    "Liverpool, United Kingdom",
    "Leeds, United Kingdom",
    "Newcastle, United Kingdom",
    "Cardiff, United Kingdom",
    "Belfast, United Kingdom",
    "Nottingham, United Kingdom",
    "Sheffield, United Kingdom",
  ],
  
  "Canada": [
    "Toronto, Canada",
    "Vancouver, Canada",
    "Montreal, Canada",
    "Calgary, Canada",
    "Ottawa, Canada",
    "Edmonton, Canada",
    "Quebec City, Canada",
    "Winnipeg, Canada",
    "Halifax, Canada",
  ],
  
  "Australia": [
    "Sydney, Australia",
    "Melbourne, Australia",
    "Brisbane, Australia",
    "Perth, Australia",
    "Adelaide, Australia",
    "Canberra, Australia",
    "Gold Coast, Australia",
    "Hobart, Australia",
  ],
  
  "Germany": [
    "Berlin, Germany",
    "Munich, Germany",
    "Frankfurt, Germany",
    "Hamburg, Germany",
    "Cologne, Germany",
    "Stuttgart, Germany",
    "Düsseldorf, Germany",
    "Dortmund, Germany",
  ],
  
  "France": [
    "Paris, France",
    "Lyon, France",
    "Marseille, France",
    "Toulouse, France",
    "Nice, France",
    "Bordeaux, France",
  ],
  
  "Singapore": [
    "Singapore",
  ],
  
  "United Arab Emirates": [
    "Dubai, UAE",
    "Abu Dhabi, UAE",
    "Sharjah, UAE",
  ],
  
  "Netherlands": [
    "Amsterdam, Netherlands",
    "Rotterdam, Netherlands",
    "The Hague, Netherlands",
    "Utrecht, Netherlands",
  ],
  
  "Ireland": [
    "Dublin, Ireland",
    "Cork, Ireland",
    "Galway, Ireland",
  ],
  
  "Switzerland": [
    "Zurich, Switzerland",
    "Geneva, Switzerland",
    "Basel, Switzerland",
    "Bern, Switzerland",
  ],
  
  "Sweden": [
    "Stockholm, Sweden",
    "Gothenburg, Sweden",
    "Malmö, Sweden",
  ],
  
  "Norway": [
    "Oslo, Norway",
    "Bergen, Norway",
  ],
  
  "Denmark": [
    "Copenhagen, Denmark",
    "Aarhus, Denmark",
  ],
  
  "Japan": [
    "Tokyo, Japan",
    "Osaka, Japan",
    "Kyoto, Japan",
    "Yokohama, Japan",
    "Nagoya, Japan",
  ],
  
  "South Korea": [
    "Seoul, South Korea",
    "Busan, South Korea",
    "Incheon, South Korea",
  ],
  
  "China": [
    "Beijing, China",
    "Shanghai, China",
    "Guangzhou, China",
    "Shenzhen, China",
    "Hong Kong",
  ],
  
  "Brazil": [
    "São Paulo, Brazil",
    "Rio de Janeiro, Brazil",
    "Brasília, Brazil",
    "Salvador, Brazil",
  ],
  
  "Mexico": [
    "Mexico City, Mexico",
    "Guadalajara, Mexico",
    "Monterrey, Mexico",
  ],
  
  "Other": [
    "Other Location",
  ],
};

export default function UploadPage() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [selectedDomain, setSelectedDomain] = useState("");
  const [selectedCountry, setSelectedCountry] = useState("");
  const [formData, setFormData] = useState({
    jobRole: "",
    location: "",
    minSalary: "",
    maxSalary: "",
    workType: "",
  });
  const [isUploading, setIsUploading] = useState(false);
  
  // Custom input states
  const [customDomain, setCustomDomain] = useState("");
  const [customRole, setCustomRole] = useState("");
  const [customLocation, setCustomLocation] = useState("");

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

  const handleDomainChange = (domain: string) => {
    setSelectedDomain(domain);
    setFormData((prev) => ({ ...prev, jobRole: "" }));
    setCustomRole("");
    setCustomDomain("");
  };

  const handleCountryChange = (country: string) => {
    setSelectedCountry(country);
    setFormData((prev) => ({ ...prev, location: "" }));
    setCustomLocation("");
  };

  const handleInputChange = (field: string, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    
    if (field === "jobRole" && !value.includes("Other")) {
      setCustomRole("");
    }
    if (field === "location" && value !== "Other Location") {
      setCustomLocation("");
    }
  };
  
  // Get final values
  const getFinalDomain = () => {
    return selectedDomain === "Other" && customDomain ? customDomain : selectedDomain;
  };
  
  const getFinalRole = () => {
    const roleIncludesOther = formData.jobRole.includes("Other");
    return roleIncludesOther && customRole ? customRole : formData.jobRole;
  };
  
  const getFinalLocation = () => {
    return formData.location === "Other Location" && customLocation ? customLocation : formData.location;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!file) {
      alert("Please upload your resume");
      return;
    }

    const finalDomain = getFinalDomain();
    const finalRole = getFinalRole();
    const finalLocation = getFinalLocation();

    if (!finalRole || !finalLocation || !formData.workType) {
      alert("Please fill in all required fields");
      return;
    }
    
    if (selectedDomain === "Other" && !customDomain) {
      alert("Please specify your field/domain");
      return;
    }
    
    if (formData.jobRole.includes("Other") && !customRole) {
      alert("Please specify your desired job role");
      return;
    }
    
    if (formData.location === "Other Location" && !customLocation) {
      alert("Please specify your preferred location");
      return;
    }

    setIsUploading(true);

    console.log("Final values:", {
      desired_role: finalRole,
      preferred_location: finalLocation,
      min_salary: formData.minSalary,
      max_salary: formData.maxSalary,
      work_type: formData.workType,
    });

    setTimeout(() => {
      setIsUploading(false);
      alert("Resume uploaded successfully! Redirecting to dashboard...");
      router.push("/dashboard");
    }, 2000);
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
              Let our AI agents analyze your profile and find the best job matches globally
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
                {/* Domain Selection */}
                <div className="space-y-2">
                  <Label htmlFor="domain" className="text-white flex items-center space-x-2">
                    <Building2 className="w-4 h-4" />
                    <span>Field / Domain *</span>
                  </Label>
                  <Select
                    value={selectedDomain}
                    onValueChange={handleDomainChange}
                  >
                    <SelectTrigger className="bg-white/10 border-white/20 text-white">
                      <SelectValue placeholder="Select your field" />
                    </SelectTrigger>
                    <SelectContent className="max-h-[300px]">
                      {Object.keys(DOMAINS_AND_ROLES).map((domain) => (
                        <SelectItem key={domain} value={domain}>
                          {domain}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  
                  {selectedDomain === "Other" && (
                    <Input
                      type="text"
                      placeholder="Enter your field/domain"
                      className="bg-white/10 border-white/20 text-white placeholder:text-gray-400 mt-2"
                      value={customDomain}
                      onChange={(e) => setCustomDomain(e.target.value)}
                    />
                  )}
                </div>

                {/* Job Role */}
                <div className="space-y-2">
                  <Label htmlFor="jobRole" className="text-white flex items-center space-x-2">
                    <FileText className="w-4 h-4" />
                    <span>Desired Job Role *</span>
                  </Label>
                  <Select
                    value={formData.jobRole}
                    onValueChange={(value) => handleInputChange("jobRole", value)}
                    disabled={!selectedDomain}
                  >
                    <SelectTrigger className="bg-white/10 border-white/20 text-white">
                      <SelectValue placeholder={selectedDomain ? "Select job role" : "Select domain first"} />
                    </SelectTrigger>
                    <SelectContent className="max-h-[300px]">
                      {selectedDomain &&
                        DOMAINS_AND_ROLES[selectedDomain as keyof typeof DOMAINS_AND_ROLES].map((role) => (
                          <SelectItem key={role} value={role}>
                            {role}
                          </SelectItem>
                        ))}
                    </SelectContent>
                  </Select>
                  
                  {formData.jobRole.includes("Other") && (
                    <Input
                      type="text"
                      placeholder="Enter your desired job role"
                      className="bg-white/10 border-white/20 text-white placeholder:text-gray-400 mt-2"
                      value={customRole}
                      onChange={(e) => setCustomRole(e.target.value)}
                    />
                  )}
                </div>

                {/* Country Selection */}
                <div className="space-y-2">
                  <Label htmlFor="country" className="text-white flex items-center space-x-2">
                    <Globe className="w-4 h-4" />
                    <span>Country / Region *</span>
                  </Label>
                  <Select
                    value={selectedCountry}
                    onValueChange={handleCountryChange}
                  >
                    <SelectTrigger className="bg-white/10 border-white/20 text-white">
                      <SelectValue placeholder="Select country" />
                    </SelectTrigger>
                    <SelectContent className="max-h-[300px]">
                      {Object.keys(GLOBAL_LOCATIONS).map((country) => (
                        <SelectItem key={country} value={country}>
                          {country}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                {/* City/Location Selection */}
                <div className="space-y-2">
                  <Label htmlFor="location" className="text-white flex items-center space-x-2">
                    <MapPin className="w-4 h-4" />
                    <span>Preferred Location *</span>
                  </Label>
                  <Select
                    value={formData.location}
                    onValueChange={(value) => handleInputChange("location", value)}
                    disabled={!selectedCountry}
                  >
                    <SelectTrigger className="bg-white/10 border-white/20 text-white">
                      <SelectValue placeholder={selectedCountry ? "Select city" : "Select country first"} />
                    </SelectTrigger>
                    <SelectContent className="max-h-[300px]">
                      {selectedCountry &&
                        GLOBAL_LOCATIONS[selectedCountry as keyof typeof GLOBAL_LOCATIONS].map((location) => (
                          <SelectItem key={location} value={location}>
                            {location}
                          </SelectItem>
                        ))}
                    </SelectContent>
                  </Select>
                  
                  {formData.location === "Other Location" && (
                    <Input
                      type="text"
                      placeholder="Enter your preferred location"
                      className="bg-white/10 border-white/20 text-white placeholder:text-gray-400 mt-2"
                      value={customLocation}
                      onChange={(e) => setCustomLocation(e.target.value)}
                    />
                  )}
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
                      <SelectItem value="Remote">Remote</SelectItem>
                      <SelectItem value="On site">On-site</SelectItem>
                      <SelectItem value="Hybrid">Hybrid</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                {/* Min Salary */}
                <div className="space-y-2">
                  <Label htmlFor="minSalary" className="text-white flex items-center space-x-2">
                    <DollarSign className="w-4 h-4" />
                    <span>Minimum Salary (₹ per year)</span>
                  </Label>
                  <Input
                    id="minSalary"
                    type="number"
                    placeholder="e.g., 500000"
                    className="bg-white/10 border-white/20 text-white placeholder:text-gray-400"
                    value={formData.minSalary}
                    onChange={(e) => handleInputChange("minSalary", e.target.value)}
                  />
                </div>

                {/* Max Salary */}
                <div className="space-y-2">
                  <Label htmlFor="maxSalary" className="text-white flex items-center space-x-2">
                    <DollarSign className="w-4 h-4" />
                    <span>Maximum Salary (₹ per year)</span>
                  </Label>
                  <Input
                    id="maxSalary"
                    type="number"
                    placeholder="e.g., 1000000"
                    className="bg-white/10 border-white/20 text-white placeholder:text-gray-400"
                    value={formData.maxSalary}
                    onChange={(e) => handleInputChange("maxSalary", e.target.value)}
                  />
                </div>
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
                <h3 className="text-white font-semibold">Global Job Matching</h3>
                <p className="text-gray-400 text-sm">
                  Find opportunities worldwide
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