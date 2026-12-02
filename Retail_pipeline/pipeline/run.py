import pandas as pd
from pipeline import rules, load


def main():
    raw = rules.read_raw()                                    
    df = rules.clean_all(raw)                                 
    issues = pd.concat(rules.issues, ignore_index=True)      
    load.save_to_mysql(df, issues)                            
    print("Pipeline finished")


if __name__ == "__main__":
    main()
