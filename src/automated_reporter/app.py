import streamlit as st
from typing import Dict, Any, List, Optional
import json
import time
import traceback
from crewai.flow.flow import Flow, listen, router, start
from crewai import Agent, Crew, Task
from crewai_tools import ScrapeWebsiteTool, SerperDevTool
from pydantic import BaseModel
from crew import ResearchCrew

# Suppress warnings for better UX
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Define structured state for the flow
class ResearchState(BaseModel):
    topic: str = ""
    research_findings: str = ""
    human_feedback: str = ""
    final_report: str = ""
    quality_score: int = 0
    approved: bool = False
    current_step: str = "not_started"

class WebResearchFlow(Flow[ResearchState]):
    
    def __init__(self):
        super().__init__()
        # Initialize tools
        self.search_tool = SerperDevTool()
        self.scrape_tool = ScrapeWebsiteTool()
        
        # Create research crew
        self.research_crew = ResearchCrew().crew()
    
    def _create_research_crew(self):
        # Research Agent
        researcher = Agent(
            role="Web Research Specialist",
            goal="Conduct comprehensive web research on given topics",
            backstory="You are an expert researcher skilled at finding reliable information online and synthesizing findings into clear, actionable insights.",
            tools=[self.search_tool, self.scrape_tool],
            verbose=True
        )
        
        # Analysis Agent
        analyst = Agent(
            role="Research Analyst",
            goal="Analyze research findings and create structured reports",
            backstory="You excel at analyzing information, identifying key insights, and presenting findings in a clear, structured format.",
            verbose=True
        )
        
        # Research Task
        research_task = Task(
            description="Research the topic: {topic}. Find current information, trends, key players, and important developments. Focus on credible sources and recent data.",
            expected_output="Comprehensive research findings with sources, key insights, and relevant data points",
            agent=researcher
        )
        
        # Analysis Task
        analysis_task = Task(
            description="Analyze the research findings and create a structured report with key insights, trends, and actionable recommendations.",
            expected_output="Structured analysis report with clear sections: Executive Summary, Key Findings, Trends, and Recommendations",
            agent=analyst,
            context=[research_task]
        )
        
        return Crew(
            agents=[researcher, analyst],
            tasks=[research_task, analysis_task],
            verbose=True
        )
    
    @start()
    def initialize_research(self):
        """Initialize the research process"""
        print("Flow initialized, ready for topic input")
        self.state.current_step = "awaiting_topic"
        return "initialized"
    
    def set_topic(self, topic: str):
        """Set the research topic"""
        self.state.topic = topic
        self.state.current_step = "topic_set"
        print(f"Topic set: {topic}")
        return self.conduct_research()
    
    def conduct_research(self):
        """Execute the research crew"""
        print("🔍 Conducting web research...")
        self.state.current_step = "researching"
        
        # Run the research crew
        result = self.research_crew.kickoff(inputs={"topic": self.state.topic})
        self.state.research_findings = result.raw
        self.state.current_step = "awaiting_review"
        
        print("✅ Research completed")
        return "research_completed"
    
    def process_human_feedback(self, feedback: str):
        """Process human feedback and route accordingly"""
        self.state.human_feedback = feedback
        
        # Simple routing logic
        feedback_lower = feedback.lower()
        
        if feedback_lower == "approve" or "approved" in feedback_lower:
            return self.finalize_report()
        elif any(word in feedback_lower for word in ["revise", "improve", "more", "better", "enhance"]):
            return self.revise_research()
        else:
            # Treat as general feedback and revise
            return self.revise_research()
    
    def revise_research(self):
        """Revise research based on human feedback"""
        print("🔄 Revising research based on feedback...")
        self.state.current_step = "revising"
        
        # Create revision crew with feedback context
        revision_agent = Agent(
            role="Research Revision Specialist",
            goal="Improve research based on human feedback",
            backstory="You specialize in refining research based on feedback and ensuring all requirements are met.",
            tools=[self.search_tool, self.scrape_tool],
            verbose=True
        )
        
        revision_task = Task(
            description=f"""
            Revise and improve the research on '{self.state.topic}' based on this feedback: {self.state.human_feedback}
            
            Original findings: {self.state.research_findings}
            
            Address the feedback concerns and provide enhanced research.
            """,
            expected_output="Revised and improved research findings addressing the human feedback",
            agent=revision_agent
        )
        
        revision_crew = Crew(
            agents=[revision_agent],
            tasks=[revision_task],
            verbose=True
        )
        
        result = revision_crew.kickoff()
        self.state.research_findings = result.raw
        self.state.current_step = "awaiting_review"
        
        return "research_revised"
    
    def finalize_report(self):
        """Create final report after approval"""
        print("✅ Creating final report...")
        self.state.current_step = "finalizing"
        
        # Create final report agent
        report_agent = Agent(
            role="Report Writer",
            goal="Create polished final reports",
            backstory="You excel at creating professional, well-structured reports that are ready for presentation.",
            verbose=True
        )
        
        report_task = Task(
            description=f"""
            Create a final, polished report based on the approved research findings.
            
            Topic: {self.state.topic}
            Research Findings: {self.state.research_findings}
            Human Feedback: {self.state.human_feedback}
            Quality Score: {self.state.quality_score}/10
            
            Format the report professionally with:
            1. Executive Summary
            2. Methodology
            3. Key Findings
            4. Analysis and Insights
            5. Recommendations
            6. Sources and References
            """,
            expected_output="Professional final report ready for presentation",
            agent=report_agent
        )
        
        report_crew = Crew(
            agents=[report_agent],
            tasks=[report_task],
            verbose=True
        )
        
        result = report_crew.kickoff()
        self.state.final_report = result.raw
        self.state.approved = True
        self.state.current_step = "completed"
        
        print("📋 Final report completed!")
        return "final_report_ready"


# Streamlit App
def initialize_session_state():
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'research_flow' not in st.session_state:
        # Only create and initialize the flow when needed, within Streamlit context
        st.session_state.research_flow = None
    if 'flow_initialized' not in st.session_state:
        st.session_state.flow_initialized = False

def get_or_create_flow():
    """Lazy initialization of the research flow"""
    if not st.session_state.get('flow_initialized', False) or st.session_state.research_flow is None:
        try:
            with st.spinner("Initializing research system..."):
                st.session_state.research_flow = WebResearchFlow()
                # Initialize the flow properly within Streamlit context
                st.session_state.research_flow.kickoff()
                st.session_state.flow_initialized = True
                st.success("✅ Research system initialized!")
        except Exception as e:
            st.error(f"❌ Failed to initialize research flow: {str(e)}")
            st.session_state.research_flow = None
            st.session_state.flow_initialized = False
            return None
    return st.session_state.research_flow

def display_chat():
    st.title("🔍 Research Assistant")
    st.markdown("Enter a research topic to begin comprehensive web research with human-in-the-loop review.")
    
    # Show initialization status
    if not st.session_state.get('flow_initialized', False):
        st.info("💡 **Getting Started:** Enter a research topic below to initialize the research system.")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

def process_user_input(user_input: str):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    try:
        # Get or create flow within Streamlit context
        flow = get_or_create_flow()
        if flow is None:
            st.session_state.messages.append({
                "role": "assistant", 
                "content": "❌ Failed to initialize research flow. Please refresh the page and try again."
            })
            return
            
        current_step = flow.state.current_step
        
        if current_step in ["awaiting_topic", "not_started"]:
            # User is providing the research topic
            st.session_state.messages.append({
                "role": "assistant", 
                "content": f"🔍 Starting research on: **{user_input}**\n\nPlease wait while I gather information..."
            })
            
            # Show progress placeholder
            progress_placeholder = st.empty()
            progress_placeholder.info("🔍 Conducting research... This may take a few moments.")
            
            try:
                result = flow.set_topic(user_input)
                progress_placeholder.empty()
                
                # Show research findings
                findings = flow.state.research_findings
                if findings:
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": f"""✅ **Research Completed!**

**Research Findings:**
{findings}

---

Please review the findings above and provide your feedback:
- Type **"approve"** to proceed with creating the final report
- Provide specific feedback if you'd like me to revise or improve the research
- Ask for more information on specific aspects"""
                    })
                else:
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": "⚠️ Research completed but no findings were generated. Please try a different topic or check your API keys."
                    })
                    
            except Exception as e:
                progress_placeholder.empty()
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": f"❌ Research failed: {str(e)}\n\nPlease try again with a different topic."
                })
            
        elif current_step == "awaiting_review":
            # User is providing feedback on research
            if user_input.lower().strip() == "approve":
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": "✅ Research approved! Creating final report..."
                })
                
                progress_placeholder = st.empty()
                progress_placeholder.info("📋 Creating final report...")
                
                try:
                    result = flow.finalize_report()
                    progress_placeholder.empty()
                    
                    # Show final report
                    report = flow.state.final_report
                    if report:
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": f"""📋 **Final Research Report**

{report}

---

Your research is now complete! You can download the report using the button below."""
                        })
                    else:
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": "⚠️ Final report creation completed but no content was generated."
                        })
                        
                except Exception as e:
                    progress_placeholder.empty()
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": f"❌ Failed to create final report: {str(e)}"
                    })
                
            else:
                # Process feedback and revise
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": f"🔄 Thank you for the feedback. Revising research based on: *{user_input}*"
                })
                
                progress_placeholder = st.empty()
                progress_placeholder.info("🔄 Revising research based on your feedback...")
                
                try:
                    result = flow.process_human_feedback(user_input)
                    progress_placeholder.empty()
                    
                    revised_findings = flow.state.research_findings
                    if revised_findings:
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": f"""✅ **Research Revised!**

**Updated Findings:**
{revised_findings}

---

Please review the revised findings and provide your feedback:
- Type **"approve"** to proceed with creating the final report
- Provide additional feedback if further improvements are needed"""
                        })
                    else:
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": "⚠️ Research revision completed but no updated findings were generated."
                        })
                        
                except Exception as e:
                    progress_placeholder.empty()
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": f"❌ Failed to revise research: {str(e)}"
                    })
                
        elif current_step == "completed":
            st.session_state.messages.append({
                "role": "assistant", 
                "content": "This research session is complete. To start a new research topic, please refresh the page or start a new session."
            })
            
        else:
            st.session_state.messages.append({
                "role": "assistant", 
                "content": f"I'm currently processing your request. Current status: {current_step}"
            })
    
    except Exception as e:
        st.session_state.messages.append({
            "role": "assistant", 
            "content": f"❌ **Error occurred:** {str(e)}\n\nPlease try again or refresh the page to start over."
        })
        st.error(f"Error details: {str(e)}")

def main():
    st.set_page_config(
        page_title="Research Assistant", 
        page_icon="🔍",
        layout="wide"
    )
    
    # Initialize session state
    initialize_session_state()
    
    # Sidebar with instructions
    with st.sidebar:
        st.header("📋 Instructions")
        st.markdown("""
        1. **Enter Topic**: Start by entering your research topic
        2. **Review**: Examine the research findings presented
        3. **Provide Feedback**: 
           - Type "approve" to accept the research
           - Or provide specific feedback for improvements
        4. **Final Report**: Receive a professionally formatted report
        5. **Download**: Save your research report
        """)
        
        st.header("📊 Status")
        
        # Safe status checking
        try:
            flow = get_or_create_flow() if st.session_state.get('flow_initialized', False) else None
            if flow and hasattr(flow, 'state') and flow.state:
                current_step = flow.state.current_step
                topic = flow.state.topic
                
                st.info(f"**Current Step:** {current_step.replace('_', ' ').title()}")
                if topic:
                    st.success(f"**Topic:** {topic}")
            else:
                st.info("**Status:** Ready to start")
        except Exception as e:
            st.info("**Status:** Initializing...")
    
    # Display chat interface
    display_chat()
    
    # Chat input
    placeholder_text = "Enter your research topic..."
    
    # Safe flow state checking
    try:
        if st.session_state.get('flow_initialized', False) and st.session_state.research_flow:
            current_step = st.session_state.research_flow.state.current_step
            if current_step == "awaiting_review":
                placeholder_text = "Provide feedback or type 'approve'..."
            elif current_step == "completed":
                placeholder_text = "Research complete. Refresh for new topic..."
    except Exception:
        # Fallback to default placeholder
        placeholder_text = "Enter your research topic..."
    
    if prompt := st.chat_input(placeholder_text):
        process_user_input(prompt)
        st.rerun()
    
    # Add download button for final report if available
    try:
        if (st.session_state.get('flow_initialized', False) and 
            st.session_state.research_flow and
            hasattr(st.session_state.research_flow, 'state') and
            st.session_state.research_flow.state.current_step == "completed" and
            st.session_state.research_flow.state.final_report):
            
            report = st.session_state.research_flow.state.final_report
            topic = st.session_state.research_flow.state.topic or "research"
            
            st.download_button(
                label="📥 Download Final Report",
                data=report,
                file_name=f"research_report_{topic.replace(' ', '_')[:20]}.md",
                mime="text/markdown",
                type="primary"
            )
    except Exception as e:
        # Silently ignore download button errors
        pass

if __name__ == "__main__":
    main()