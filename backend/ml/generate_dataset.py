"""
Generates a high-quality, realistic training dataset for the resume classifier.
Run:  python -m ml.generate_dataset
Outputs: dataset.csv  (resume_text, category)
"""
import random
import csv
import os

random.seed(42)

# ---------------------------------------------------------------------------
# Role-specific vocabulary pools
# ---------------------------------------------------------------------------
ROLE_DATA = {
    "Frontend Developer": {
        "skills": [
            "JavaScript", "TypeScript", "React", "Next.js", "Vue.js", "Angular",
            "HTML5", "CSS3", "Tailwind CSS", "SASS", "Redux", "Zustand",
            "Webpack", "Vite", "Jest", "React Testing Library", "Storybook",
            "Figma", "REST API", "GraphQL", "Axios", "Framer Motion",
        ],
        "projects": [
            "Built a responsive e-commerce storefront using React and Tailwind CSS",
            "Developed a real-time dashboard with Next.js and WebSockets",
            "Created a component library with Storybook and TypeScript",
            "Implemented lazy loading and code splitting to improve Lighthouse score by 40%",
            "Built a multi-step form wizard with React Hook Form and Zod validation",
            "Developed a Progressive Web App with offline support using Service Workers",
            "Migrated a legacy jQuery application to React with TypeScript",
            "Built an accessible UI component library following WCAG 2.1 guidelines",
        ],
        "summary_templates": [
            "Frontend Developer with {n} years of experience building responsive, accessible web applications using React and TypeScript.",
            "Passionate UI engineer specializing in React, Next.js, and modern CSS frameworks with {n} years of industry experience.",
            "Creative frontend developer with expertise in JavaScript, React, and performance optimization across {n} years.",
        ],
        "certs": [
            "Meta Frontend Developer Certificate",
            "Google UX Design Certificate",
            "AWS Certified Cloud Practitioner",
        ],
    },

    "Backend Developer": {
        "skills": [
            "Python", "Node.js", "Express.js", "Django", "FastAPI", "Flask",
            "Java", "Spring Boot", "Go", "PostgreSQL", "MySQL", "MongoDB",
            "Redis", "Docker", "AWS", "REST API", "GraphQL", "Microservices",
            "JWT", "OAuth2", "RabbitMQ", "Kafka", "Nginx", "Linux",
        ],
        "projects": [
            "Designed and built a RESTful API serving 1M+ requests per day using FastAPI",
            "Implemented a microservices architecture with Docker and Kubernetes",
            "Built a real-time notification system using WebSockets and Redis pub/sub",
            "Developed a JWT-based authentication service with refresh token rotation",
            "Created a data pipeline processing 500K records daily using Python and PostgreSQL",
            "Built a rate-limiting middleware for an Express.js API gateway",
            "Implemented database sharding strategy reducing query latency by 60%",
            "Developed a GraphQL API with DataLoader for N+1 query optimization",
        ],
        "summary_templates": [
            "Backend Developer with {n} years of experience building scalable APIs and distributed systems using Python and Node.js.",
            "Server-side engineer specializing in microservices, REST APIs, and cloud infrastructure with {n} years of experience.",
            "Backend engineer with {n} years building high-performance systems with Python, PostgreSQL, and Docker.",
        ],
        "certs": [
            "AWS Certified Developer Associate",
            "MongoDB Certified Developer",
            "Google Cloud Professional Developer",
        ],
    },

    "Full Stack Developer": {
        "skills": [
            "JavaScript", "TypeScript", "React", "Node.js", "Express.js",
            "MongoDB", "PostgreSQL", "HTML5", "CSS3", "Tailwind CSS",
            "REST API", "JWT", "Docker", "AWS", "Git", "Redux",
            "Next.js", "GraphQL", "Firebase", "Nginx",
        ],
        "projects": [
            "Built a full-stack SaaS application with React frontend and Node.js backend",
            "Developed a real-time chat application using Socket.io, React, and MongoDB",
            "Created a MERN stack e-commerce platform with Stripe payment integration",
            "Built a blog platform with Next.js, PostgreSQL, and Prisma ORM",
            "Developed a project management tool with drag-and-drop using React DnD",
            "Implemented CI/CD pipeline with GitHub Actions for automated deployment",
            "Built a multi-tenant SaaS dashboard with role-based access control",
            "Created a REST API with Express.js and documented it with Swagger",
        ],
        "summary_templates": [
            "Full Stack Developer with {n} years of experience building end-to-end web applications using MERN stack.",
            "Versatile full stack engineer proficient in React, Node.js, and cloud deployment with {n} years of experience.",
            "Full stack developer with {n} years building scalable web apps from database design to responsive UI.",
        ],
        "certs": [
            "Meta Full Stack Developer Certificate",
            "AWS Certified Solutions Architect",
            "MongoDB Certified Developer",
        ],
    },

    "QA Engineer": {
        "skills": [
            "Selenium", "Cypress", "Playwright", "Pytest", "JUnit", "TestNG",
            "Postman", "JMeter", "JIRA", "Manual Testing", "Automation Testing",
            "API Testing", "Performance Testing", "Test Cases", "Bug Tracking",
            "Python", "Java", "JavaScript", "BDD", "Cucumber", "Appium",
        ],
        "projects": [
            "Built an end-to-end test automation framework using Selenium and Python",
            "Implemented API test suite with Postman and Newman for CI integration",
            "Developed a BDD test framework using Cucumber and Java",
            "Created performance test scripts with JMeter for load testing",
            "Built a cross-browser testing pipeline using Playwright and GitHub Actions",
            "Reduced regression testing time by 70% through automation with Cypress",
            "Implemented mobile app testing using Appium for Android and iOS",
            "Developed a test data management system for automated test suites",
        ],
        "summary_templates": [
            "QA Engineer with {n} years of experience in manual and automation testing using Selenium and Cypress.",
            "Quality assurance professional specializing in test automation, API testing, and performance testing with {n} years of experience.",
            "Detail-oriented QA engineer with {n} years ensuring software quality through comprehensive testing strategies.",
        ],
        "certs": [
            "ISTQB Certified Tester Foundation Level",
            "Selenium WebDriver Certification",
            "AWS Certified Cloud Practitioner",
        ],
    },

    "AI Engineer": {
        "skills": [
            "Python", "TensorFlow", "PyTorch", "Scikit-learn", "Keras",
            "NLP", "Computer Vision", "OpenCV", "Pandas", "NumPy",
            "Transformers", "Hugging Face", "LLM", "LangChain", "OpenAI",
            "Generative AI", "MLOps", "Docker", "FastAPI", "Data Science",
            "BERT", "GPT", "Stable Diffusion", "RAG",
        ],
        "projects": [
            "Built a document classification system using BERT with 94% accuracy",
            "Developed a real-time object detection pipeline using YOLOv8 and OpenCV",
            "Created a RAG-based chatbot using LangChain and OpenAI GPT-4",
            "Implemented a recommendation engine using collaborative filtering",
            "Built a sentiment analysis API using Hugging Face Transformers",
            "Developed an MLOps pipeline with MLflow for model versioning and deployment",
            "Created a generative AI image tool using Stable Diffusion fine-tuning",
            "Built a speech-to-text system using Whisper and FastAPI",
        ],
        "summary_templates": [
            "AI Engineer with {n} years of experience building ML models and deploying AI solutions using TensorFlow and PyTorch.",
            "Machine learning engineer specializing in NLP, computer vision, and LLM applications with {n} years of experience.",
            "AI/ML engineer with {n} years developing production-grade deep learning systems and generative AI applications.",
        ],
        "certs": [
            "TensorFlow Developer Certificate",
            "AWS Certified Machine Learning Specialty",
            "Deep Learning Specialization (Coursera)",
        ],
    },

    "DevOps Engineer": {
        "skills": [
            "Docker", "Kubernetes", "AWS", "Terraform", "Ansible", "Jenkins",
            "GitHub Actions", "GitLab CI", "Linux", "Bash", "Python",
            "Nginx", "Prometheus", "Grafana", "ELK Stack", "CI/CD",
            "Helm", "ArgoCD", "Vault", "Consul", "Microservices",
        ],
        "projects": [
            "Designed and implemented a Kubernetes cluster on AWS EKS for 50+ microservices",
            "Built a complete CI/CD pipeline using Jenkins and Docker reducing deployment time by 80%",
            "Implemented infrastructure as code using Terraform for multi-region AWS deployment",
            "Set up centralized logging and monitoring with ELK Stack and Grafana",
            "Automated server provisioning using Ansible playbooks",
            "Implemented GitOps workflow using ArgoCD and Helm charts",
            "Built a disaster recovery system with automated failover and backup",
            "Reduced cloud infrastructure costs by 35% through resource optimization",
        ],
        "summary_templates": [
            "DevOps Engineer with {n} years of experience in CI/CD, containerization, and cloud infrastructure using AWS and Kubernetes.",
            "Infrastructure engineer specializing in Docker, Kubernetes, and Terraform with {n} years of experience.",
            "DevOps professional with {n} years automating deployments and managing cloud infrastructure at scale.",
        ],
        "certs": [
            "AWS Certified DevOps Engineer Professional",
            "Certified Kubernetes Administrator (CKA)",
            "HashiCorp Certified Terraform Associate",
        ],
    },

    "Cyber Security": {
        "skills": [
            "Ethical Hacking", "Penetration Testing", "Networking", "Linux",
            "SIEM", "Splunk", "Firewalls", "Incident Response", "Wireshark",
            "Metasploit", "Kali Linux", "Burp Suite", "SOC", "OSINT",
            "Cryptography", "Vulnerability Assessment", "Nessus", "Nmap",
            "Python", "Bash", "OWASP", "Zero Trust",
        ],
        "projects": [
            "Conducted penetration testing for a financial institution identifying 15 critical vulnerabilities",
            "Built a SIEM dashboard using Splunk for real-time threat detection",
            "Implemented a zero-trust network architecture for a 500-employee organization",
            "Developed automated vulnerability scanning pipeline using Nessus and Python",
            "Performed web application security assessment using Burp Suite and OWASP methodology",
            "Created incident response playbooks reducing MTTR by 50%",
            "Built a threat intelligence platform aggregating OSINT feeds",
            "Implemented network traffic analysis using Wireshark and custom Python scripts",
        ],
        "summary_templates": [
            "Cyber Security professional with {n} years of experience in penetration testing, ethical hacking, and incident response.",
            "Security engineer specializing in vulnerability assessment, SIEM, and network security with {n} years of experience.",
            "Cybersecurity analyst with {n} years protecting enterprise systems through proactive threat hunting and security monitoring.",
        ],
        "certs": [
            "Certified Ethical Hacker (CEH)",
            "CompTIA Security+",
            "Offensive Security Certified Professional (OSCP)",
        ],
    },

    "Blockchain Developer": {
        "skills": [
            "Solidity", "Ethereum", "Web3.js", "Ethers.js", "Hardhat",
            "Truffle", "Smart Contracts", "DeFi", "NFT", "IPFS",
            "JavaScript", "TypeScript", "React", "Node.js", "Python",
            "Blockchain", "Polygon", "Chainlink", "OpenZeppelin",
        ],
        "projects": [
            "Developed and deployed ERC-20 token smart contracts on Ethereum mainnet",
            "Built a DeFi lending protocol with Solidity and Hardhat",
            "Created an NFT marketplace with React frontend and Solidity smart contracts",
            "Implemented a DAO governance system using OpenZeppelin contracts",
            "Built a cross-chain bridge using Chainlink CCIP",
            "Developed a yield farming protocol with automated compounding",
            "Created a decentralized identity system using DIDs and IPFS",
            "Built a blockchain-based supply chain tracking system",
        ],
        "summary_templates": [
            "Blockchain Developer with {n} years of experience building smart contracts and DeFi protocols on Ethereum.",
            "Web3 engineer specializing in Solidity, smart contracts, and decentralized applications with {n} years of experience.",
            "Blockchain developer with {n} years creating secure, audited smart contracts and DeFi applications.",
        ],
        "certs": [
            "Certified Blockchain Developer (CBD)",
            "Ethereum Developer Certification",
            "ConsenSys Blockchain Developer Bootcamp",
        ],
    },

    "Mobile App Developer": {
        "skills": [
            "Flutter", "Dart", "React Native", "Kotlin", "Swift",
            "Android", "iOS", "Firebase", "API Integration", "Mobile UI",
            "Play Store", "App Store", "SQLite", "Hive", "Provider",
            "Riverpod", "GetX", "Xcode", "Android Studio", "Figma",
        ],
        "projects": [
            "Built a cross-platform fitness tracking app using Flutter with 50K+ downloads",
            "Developed an iOS e-commerce app using Swift and SwiftUI",
            "Created a real-time messaging app using React Native and Firebase",
            "Built an Android food delivery app with Kotlin and Google Maps integration",
            "Developed a Flutter app with offline-first architecture using Hive",
            "Created a health monitoring app integrating with wearable device APIs",
            "Built a multi-language Flutter app with localization support",
            "Developed a video streaming app for iOS and Android with adaptive bitrate",
        ],
        "summary_templates": [
            "Mobile App Developer with {n} years of experience building cross-platform apps using Flutter and React Native.",
            "iOS and Android developer specializing in Flutter, Kotlin, and Swift with {n} years of experience.",
            "Mobile engineer with {n} years delivering high-quality apps to Play Store and App Store.",
        ],
        "certs": [
            "Google Associate Android Developer",
            "Apple Certified iOS Developer",
            "Flutter Certified Application Developer",
        ],
    },

    "Data Analyst": {
        "skills": [
            "SQL", "Python", "Excel", "Power BI", "Tableau", "Pandas",
            "NumPy", "Statistics", "Data Visualization", "Analytics",
            "Reporting", "Matplotlib", "Seaborn", "R", "Google Analytics",
            "A/B Testing", "ETL", "Data Cleaning", "Looker", "Snowflake",
        ],
        "projects": [
            "Built an interactive sales dashboard in Power BI reducing reporting time by 60%",
            "Performed customer segmentation analysis using K-means clustering in Python",
            "Developed automated ETL pipeline processing 2M records daily",
            "Created a churn prediction model with 87% accuracy using scikit-learn",
            "Built a real-time analytics dashboard using Tableau and SQL Server",
            "Conducted A/B testing analysis increasing conversion rate by 23%",
            "Developed a financial forecasting model using time series analysis",
            "Built a data quality monitoring system with automated alerting",
        ],
        "summary_templates": [
            "Data Analyst with {n} years of experience transforming data into actionable insights using SQL, Python, and Power BI.",
            "Analytics professional specializing in data visualization, statistical analysis, and business intelligence with {n} years of experience.",
            "Data analyst with {n} years helping organizations make data-driven decisions through advanced analytics and reporting.",
        ],
        "certs": [
            "Google Data Analytics Certificate",
            "Microsoft Power BI Data Analyst",
            "Tableau Desktop Specialist",
        ],
    },
}

EDUCATION_POOL = [
    "B.Tech in Computer Science from IIT Delhi (2019)",
    "B.E. in Information Technology from VTU (2020)",
    "B.Sc. in Computer Science from University of Mumbai (2021)",
    "M.Tech in Software Engineering from NIT Trichy (2022)",
    "B.Tech in Electronics and Communication from BITS Pilani (2018)",
    "B.Sc. in Data Science from Manipal University (2021)",
    "M.S. in Computer Science from Georgia Tech (2022)",
    "B.Tech in Computer Science from Anna University (2020)",
]

EXPERIENCE_TEMPLATES = [
    "{role} at {company} ({start}–{end}): {responsibility}",
]

COMPANIES = [
    "TCS", "Infosys", "Wipro", "HCL Technologies", "Tech Mahindra",
    "Accenture", "Cognizant", "Capgemini", "IBM India", "Oracle India",
    "Amazon India", "Microsoft India", "Google India", "Flipkart",
    "Zomato", "Swiggy", "Razorpay", "CRED", "Freshworks", "Zoho",
]

RESPONSIBILITIES = {
    "Frontend Developer": [
        "Developed reusable React components for the design system",
        "Optimized web performance achieving 95+ Lighthouse score",
        "Collaborated with UX designers to implement pixel-perfect interfaces",
        "Integrated REST APIs and managed state with Redux",
    ],
    "Backend Developer": [
        "Designed and implemented RESTful APIs consumed by mobile and web clients",
        "Optimized database queries reducing average response time by 45%",
        "Implemented caching strategies using Redis improving throughput",
        "Led migration from monolith to microservices architecture",
    ],
    "Full Stack Developer": [
        "Built end-to-end features from database schema to React UI",
        "Implemented authentication system with JWT and refresh tokens",
        "Deployed applications on AWS using Docker and Nginx",
        "Mentored junior developers and conducted code reviews",
    ],
    "QA Engineer": [
        "Designed and executed comprehensive test plans for web applications",
        "Built automation test suite reducing regression testing time by 65%",
        "Performed API testing using Postman and automated with Newman",
        "Collaborated with developers to identify and resolve defects early",
    ],
    "AI Engineer": [
        "Trained and deployed NLP models for text classification tasks",
        "Built ML pipelines using MLflow for experiment tracking",
        "Integrated LLM APIs into production applications",
        "Optimized model inference latency by 40% using quantization",
    ],
    "DevOps Engineer": [
        "Managed Kubernetes clusters hosting 100+ microservices",
        "Implemented GitOps workflows reducing deployment failures by 80%",
        "Built monitoring dashboards with Prometheus and Grafana",
        "Automated infrastructure provisioning using Terraform",
    ],
    "Cyber Security": [
        "Conducted quarterly penetration tests for web and mobile applications",
        "Monitored security events using SIEM and responded to incidents",
        "Performed vulnerability assessments and remediation tracking",
        "Developed security awareness training for 200+ employees",
    ],
    "Blockchain Developer": [
        "Developed and audited Solidity smart contracts for DeFi protocols",
        "Built Web3 frontend integrations using Ethers.js and React",
        "Implemented token economics and governance mechanisms",
        "Optimized gas usage reducing transaction costs by 30%",
    ],
    "Mobile App Developer": [
        "Developed cross-platform mobile apps using Flutter with 4.8+ store rating",
        "Integrated payment gateways and third-party SDKs",
        "Implemented push notifications and deep linking",
        "Optimized app performance reducing startup time by 50%",
    ],
    "Data Analyst": [
        "Created executive dashboards in Power BI for C-suite reporting",
        "Performed statistical analysis to identify revenue growth opportunities",
        "Automated data collection and cleaning pipelines using Python",
        "Presented data-driven insights to stakeholders improving decision-making",
    ],
}


def generate_resume(role: str, idx: int) -> str:
    """Generate a realistic resume text for a given role."""
    data = ROLE_DATA[role]
    years = random.randint(1, 8)

    # Summary
    summary = random.choice(data["summary_templates"]).format(n=years)

    # Skills — pick 8–14 randomly
    num_skills = random.randint(8, min(14, len(data["skills"])))
    skills = random.sample(data["skills"], num_skills)
    skills_text = "Skills: " + ", ".join(skills)

    # Projects — pick 2–4
    num_projects = random.randint(2, min(4, len(data["projects"])))
    projects = random.sample(data["projects"], num_projects)
    projects_text = "Projects:\n" + "\n".join(f"- {p}" for p in projects)

    # Experience — 1–3 positions
    num_exp = random.randint(1, 3)
    exp_lines = []
    for _ in range(num_exp):
        company = random.choice(COMPANIES)
        start_year = 2024 - years - random.randint(0, 2)
        end_year = start_year + random.randint(1, 3)
        resp = random.choice(RESPONSIBILITIES[role])
        exp_lines.append(
            f"{role} at {company} ({start_year}–{min(end_year, 2024)}): {resp}"
        )
    experience_text = "Experience:\n" + "\n".join(exp_lines)

    # Education
    education = random.choice(EDUCATION_POOL)
    education_text = f"Education: {education}"

    # Certifications
    cert = random.choice(data["certs"])
    cert_text = f"Certifications: {cert}"

    # Compose resume
    name = f"Candidate_{role.replace(' ', '_')}_{idx}"
    email = f"candidate{idx}@email.com"
    phone = f"+91 9{random.randint(100000000, 999999999)}"

    resume = f"""
{name}
{email} | {phone}

Summary:
{summary}

{skills_text}

{experience_text}

{projects_text}

{education_text}

{cert_text}
""".strip()

    return resume


def generate_dataset(samples_per_role: int = 120) -> None:
    """Generate dataset.csv with balanced samples across all roles."""
    rows = []
    for role in ROLE_DATA:
        for i in range(samples_per_role):
            text = generate_resume(role, i)
            rows.append({"resume_text": text, "category": role})

    # Shuffle
    random.shuffle(rows)

    output_path = os.path.join(os.path.dirname(__file__), "..", "dataset.csv")
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["resume_text", "category"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Dataset generated: {len(rows)} samples across {len(ROLE_DATA)} roles")
    print(f"Saved to: {os.path.abspath(output_path)}")


if __name__ == "__main__":
    generate_dataset()
