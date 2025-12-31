"""
Claude-based Summary Agent for shipment analysis
Pure AI-driven: Analyzes COMPLETE JSON data to generate insights
"""
import os
from typing import Dict, List
import json

try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    from config import CLAUDE_API_KEY, CLAUDE_MODEL
except ImportError:
    CLAUDE_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    CLAUDE_MODEL = "claude-3-5-sonnet-20241022"


class ShipmentSummaryAgent:
    """
    Pure AI agent - Analyzes complete JSON data to generate insights.
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or CLAUDE_API_KEY
        self.model = CLAUDE_MODEL
        self.client = None
        
        if ANTHROPIC_AVAILABLE and self.api_key:
            try:
                self.client = Anthropic(api_key=self.api_key)
            except Exception as e:
                print(f"Failed to initialize Claude: {e}")
    
    def analyze_shipments(self, status_analysis: Dict, lsp_analysis: Dict) -> List[Dict]:
        """Analyze complete JSON and generate 4 insights."""
        
        if self.client:
            try:
                return self._generate_ai_summaries(status_analysis, lsp_analysis)
            except Exception as e:
                print(f"Claude error: {e}")
        
        # Fallback - analyze complete JSON manually
        return self._analyze_complete_json(status_analysis, lsp_analysis)
    
    def _generate_ai_summaries(self, status_analysis: Dict, lsp_analysis: Dict) -> List[Dict]:
        """Send complete JSON to Claude for analysis."""
        
        raw_json = json.dumps({
            "status_analysis": status_analysis,
            "lsp_analysis": lsp_analysis
        }, indent=2)
        
        prompt = f"""Here is complete shipment delay data in JSON format:

{raw_json}

Analyze ALL the data - statuses, delay breakdowns (delay_by_1_day, delay_by_2_days, etc.), LSP info, and totals.

Generate exactly 4 informative summary points for a business dashboard.
Each point should highlight important patterns or insights from the complete data.

Return ONLY a JSON array:
[
  {{"count": <relevant_number>, "text": "<one line insight>"}},
  {{"count": <relevant_number>, "text": "<one line insight>"}},
  {{"count": <relevant_number>, "text": "<one line insight>"}},
  {{"count": <relevant_number>, "text": "<one line insight>"}}
]"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}]
        )
        
        text = response.content[0].text.strip()
        
        if text.startswith("["):
            return json.loads(text)[:4]
        start = text.find("[")
        end = text.rfind("]") + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])[:4]
        
        return self._analyze_complete_json(status_analysis, lsp_analysis)
    
    def _analyze_complete_json(self, status_analysis: Dict, lsp_analysis: Dict) -> List[Dict]:
        """
        Fallback: Analyze complete JSON data manually.
        Look at all fields, not just grand_total.
        """
        
        data = status_analysis.get("data", [])
        totals = status_analysis.get("totals", {})
        lsp_data = lsp_analysis.get("data", [])
        
        insights = []
        
        # Insight 1: Total delayed shipments
        grand_total = totals.get("grand_total", 0) or 0
        if grand_total > 0:
            insights.append({
                "count": grand_total,
                "text": f"{grand_total} total shipments have crossed TAT and require attention."
            })
        
        # Insight 2: Analyze delay distribution
        delay_5_plus = totals.get("delay_by_5_plus_days", 0) or 0
        delay_1 = totals.get("delay_by_1_day", 0) or 0
        
        if delay_5_plus > 0:
            insights.append({
                "count": delay_5_plus,
                "text": f"{delay_5_plus} shipments are delayed by 5+ days - critical priority for resolution."
            })
        elif delay_1 > 0:
            insights.append({
                "count": delay_1,
                "text": f"{delay_1} shipments are delayed by 1 day - quick intervention possible."
            })
        
        # Insight 3: Find most impacted status
        if data:
            top_status = max(data, key=lambda x: x.get("grand_total", 0) or 0)
            count = top_status.get("grand_total", 0) or 0
            status = top_status.get("status", "Unknown")
            if count > 0:
                insights.append({
                    "count": count,
                    "text": f"{count} shipments are in '{status}' - highest volume status."
                })
        
        # Insight 4: LSP distribution
        if lsp_data:
            lsp_count = len([l for l in lsp_data if (l.get("grand_total", 0) or 0) > 0])
            top_lsp = max(lsp_data, key=lambda x: x.get("grand_total", 0) or 0)
            lsp_name = top_lsp.get("lsp_name", "Unknown")
            lsp_total = top_lsp.get("grand_total", 0) or 0
            if lsp_total > 0:
                insights.append({
                    "count": lsp_total,
                    "text": f"{lsp_total} shipments are with {lsp_name.split()[0]} - primary LSP."
                })
        
        # Pad if needed
        while len(insights) < 4:
            # Look for any other interesting data
            remaining_data = [r for r in data if (r.get("grand_total", 0) or 0) > 0]
            if remaining_data and len(insights) < len(remaining_data):
                row = remaining_data[len(insights)]
                insights.append({
                    "count": row.get("grand_total", 0) or 0,
                    "text": f"{row.get('grand_total', 0)} shipments in '{row.get('status', 'Other')}' status."
                })
            else:
                insights.append({"count": 0, "text": "No additional insights available."})
        
        return insights[:4]


def get_shipment_insights(status_analysis: Dict, lsp_analysis: Dict, api_key: str = None) -> List[Dict]:
    """Get 4 insights from complete shipment data."""
    agent = ShipmentSummaryAgent(api_key=api_key)
    return agent.analyze_shipments(status_analysis, lsp_analysis)
