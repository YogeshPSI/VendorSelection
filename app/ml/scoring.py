from app.schemas.vendor import VendorScoringResult

class MLScoringService:
    """
    Mock Machine Learning service for scoring vendors based on their features.
    In a real production environment, this would call a deployed ML model endpoint
    or run local inference.
    """
    
    @staticmethod
    def score_vendor(annual_revenue: float, years_in_business: int, employee_count: int) -> VendorScoringResult:
        # A simple mock logic to simulate an ML model's behavior.
        base_score = 0.5
        
        # Add points for revenue
        if annual_revenue > 10000000:
            base_score += 0.2
        elif annual_revenue > 5000000:
            base_score += 0.1
            
        # Add points for experience
        if years_in_business > 10:
            base_score += 0.15
        elif years_in_business > 5:
            base_score += 0.05
            
        # Add points for size
        if employee_count > 100:
            base_score += 0.1
            
        # Cap at 0.99
        final_score = min(0.99, base_score)
        
        # Determine risk and recommendation based on score
        if final_score > 0.8:
            risk_level = "Low"
            recommendation = "Preferred Vendor"
        elif final_score > 0.6:
            risk_level = "Medium"
            recommendation = "Acceptable Vendor"
        else:
            risk_level = "High"
            recommendation = "Use with Caution"
            
        return VendorScoringResult(
            vendor_score=round(final_score, 2),
            risk_level=risk_level,
            recommendation=recommendation
        )
