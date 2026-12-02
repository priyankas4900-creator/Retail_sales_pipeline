import pandas as pd
from pipeline.rules import is_cancellation, fill_weekend_rates


def test_r2_cancellation_only_when_invoice_starts_with_c():
    assert is_cancellation("C536379") == True      
    assert is_cancellation("536365") == False    


def test_r7_weekend_uses_the_earlier_rate():
    fx = pd.DataFrame({"rate_date": ["2010-12-03", "2010-12-06"],   
                       "rate": ["1.60", "1.58"]})
    result = fill_weekend_rates(fx)
    assert len(result) == 4                                        
    saturday = result[result["day"] == "2010-12-04"].iloc[0]
    assert saturday["rate"] == "1.60"                                
    assert saturday["rate_from"] == "2010-12-03"
