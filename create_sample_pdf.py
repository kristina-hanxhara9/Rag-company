"""
Generate a sample Channel Definitions & Classification PDF.
Run once: python create_sample_pdf.py
Replace data/channel_definitions.pdf with your own PDF at any time.
"""

from pathlib import Path

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.units import inch
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False


CHANNEL_DEFINITIONS = """
CHANNEL DEFINITION & CLASSIFICATION GUIDE

1. VALUE-ADDED RESELLER (VAR)
Definition: A company that purchases products from manufacturers or distributors, adds value through customization, integration, services, or bundling, and resells the enhanced solution to end customers.
Key Characteristics:
- Adds technical expertise, implementation, or customization
- Typically focused on a specific vertical or technology area
- Provides pre-sales consulting and post-sales support
- Often holds vendor certifications
Examples: IT solution providers, system integrators at the SMB level

2. MANAGED SERVICE PROVIDER (MSP)
Definition: A company that remotely manages a customer's IT infrastructure and/or end-user systems on a proactive basis under a subscription or recurring-revenue model.
Key Characteristics:
- Recurring monthly revenue model (MRR)
- Remote monitoring and management (RMM) tools
- Help desk / service desk operations
- Patch management, backup, cybersecurity services
Examples: IT firms offering "IT-as-a-Service", remote NOC services

3. SYSTEM INTEGRATOR (SI)
Definition: A company that specializes in bringing together component subsystems into a whole and ensuring that those subsystems function together as a unified solution.
Key Characteristics:
- Deep technical expertise across multiple technologies
- Large-scale project-based engagements
- Custom development and middleware integration
- Often works with enterprise-level customers
Examples: Accenture, Deloitte Digital, Wipro, large consulting firms

4. INDEPENDENT SOFTWARE VENDOR (ISV)
Definition: A company that develops, markets, and sells software that runs on one or more hardware or operating-system platforms.
Key Characteristics:
- Owns proprietary software intellectual property
- Revenue from licenses, subscriptions, or SaaS fees
- May have a partner ecosystem of its own
- Focuses on a specific business function or vertical
Examples: Salesforce, HubSpot, Atlassian, niche vertical SaaS companies

5. DISTRIBUTOR
Definition: A company that acts as an intermediary between manufacturers/vendors and resellers or retailers, providing logistics, credit, and aggregation services.
Key Characteristics:
- High-volume, low-margin product movement
- Provides credit facilities to channel partners
- Warehousing and logistics capabilities
- Technical pre-sales support and training for partners
Examples: Ingram Micro, TD SYNNEX, Arrow Electronics

6. ORIGINAL EQUIPMENT MANUFACTURER (OEM)
Definition: A company that manufactures products or components that are purchased by another company and retailed under the purchasing company's brand.
Key Characteristics:
- Produces hardware or software components
- Products embedded or white-labeled by partners
- Licensing and royalty-based revenue models
- Deep R&D and manufacturing capabilities
Examples: Intel (processors), Foxconn, Quanta Computer

7. CONSULTANT / ADVISORY FIRM
Definition: A company that provides expert advice and strategic guidance to businesses, often without directly reselling or implementing technology products.
Key Characteristics:
- Revenue from billable hours or project fees
- Vendor-agnostic (or multi-vendor) recommendations
- Focus on strategy, assessment, and roadmap planning
- May influence purchasing decisions without transacting
Examples: McKinsey, Gartner, Forrester, boutique IT advisory firms

8. TELECOMMUNICATIONS / CARRIER
Definition: A company that provides communication services such as internet, phone, and data connectivity, often bundling technology solutions on top of connectivity.
Key Characteristics:
- Owns or leases network infrastructure
- Recurring revenue from connectivity subscriptions
- Bundling of UCaaS, SD-WAN, security, and cloud services
- Large install base of business customers
Examples: AT&T Business, Verizon Enterprise, Lumen Technologies

9. CLOUD SERVICE PROVIDER (CSP)
Definition: A company that delivers cloud computing resources—infrastructure, platforms, or software—on demand over the internet.
Key Characteristics:
- Pay-as-you-go or subscription pricing
- Scalable infrastructure (IaaS, PaaS, SaaS)
- Global data center footprint
- Marketplace and partner ecosystems
Examples: AWS, Microsoft Azure, Google Cloud Platform

10. RETAILER / E-TAILER
Definition: A company that sells products directly to end consumers or businesses through physical stores or online storefronts.
Key Characteristics:
- High-volume, transactional sales model
- Broad product catalog across many categories
- Minimal customization or professional services
- Focus on price competitiveness and convenience
Examples: Amazon Business, Best Buy, CDW, Newegg

11. AGENT / BROKER / REFERRAL PARTNER
Definition: An individual or company that refers leads or facilitates sales on behalf of a vendor without taking ownership of the product, earning a commission or referral fee.
Key Characteristics:
- Does not hold inventory or fulfill orders
- Revenue from commissions, referral fees, or SPIFs
- Relationship-driven sales approach
- Often operates in telecom, SaaS, or insurance sectors
Examples: Technology Solutions Brokerage (TSB), master agents, affiliate partners

12. HYBRID / MULTI-MODEL PARTNER
Definition: A company that operates across multiple channel models simultaneously, combining elements of reselling, services, consulting, and managed services.
Key Characteristics:
- Diversified revenue streams (product, services, recurring)
- Adapts model based on customer need
- May hold multiple vendor certifications and partnerships
- Increasingly common in modern channel ecosystems
Examples: Large regional IT firms, "born-in-the-cloud" partners
"""


def create_pdf(output_path: str = "data/channel_definitions.pdf"):
    if not HAS_REPORTLAB:
        # Fallback: write a plain-text file that PyPDF can still read
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        txt_path = output_path  # keep .pdf extension; loader handles it
        Path(txt_path).write_text(CHANNEL_DEFINITIONS.strip())
        print(f"[reportlab not installed] Wrote plain-text fallback to {txt_path}")
        return

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(output_path, pagesize=letter,
                            topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title2", parent=styles["Title"], fontSize=18,
                                  spaceAfter=20)
    heading_style = ParagraphStyle("Heading", parent=styles["Heading2"],
                                    fontSize=13, spaceAfter=6, spaceBefore=14)
    body_style = ParagraphStyle("Body", parent=styles["BodyText"],
                                 fontSize=10, leading=14, spaceAfter=4)
    story = []
    for line in CHANNEL_DEFINITIONS.strip().splitlines():
        line = line.strip()
        if not line:
            story.append(Spacer(1, 8))
        elif line == line.upper() and len(line) > 10:
            story.append(Paragraph(line, title_style))
        elif line[0].isdigit() and "." in line[:3]:
            story.append(Paragraph(line, heading_style))
        else:
            story.append(Paragraph(line, body_style))
    doc.build(story)
    print(f"PDF created at {output_path}")


if __name__ == "__main__":
    create_pdf()
