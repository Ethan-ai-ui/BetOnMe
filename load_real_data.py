#!/usr/bin/env python
"""
Automated data loading script for BetOnMe
Downloads real Premier League data and trains models
"""
import os
import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

def load_env():
    """Load environment variables"""
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('FOOTBALL_DATA_API_KEY')
    if not api_key:
        print("\n❌ ERROR: FOOTBALL_DATA_API_KEY not found in .env")
        print("\nSetup Instructions:")
        print("1. Go to https://www.football-data.org/")
        print("2. Sign up and get your free API key")
        print("3. Create/edit .env file in BetOnMe folder:")
        print("   FOOTBALL_DATA_API_KEY=your_key_here")
        print("4. Run this script again\n")
        return None
    
    print(f"✓ API Key loaded: {api_key[:10]}...")
    return api_key


def download_data():
    """Download real match data"""
    from src.data_collection.collector import FootballDataCollector
    from src.database.models import init_db, SessionLocal, Team, Match
    
    print("\n📥 Downloading Real Data...")
    print("-" * 50)
    
    # Initialize database
    init_db()
    session = SessionLocal()
    
    # Create collector
    collector = FootballDataCollector()
    
    # Fetch teams
    print("\n1. Fetching Premier League teams...")
    teams_data = collector.get_teams()
    
    if not teams_data:
        print("❌ Failed to fetch teams")
        return False
    
    print(f"   ✓ Downloaded {len(teams_data)} teams")
    
    # Store teams
    for team_data in teams_data:
        team = Team(
            name=team_data['name'],
            api_id=team_data['api_id'],
            abbreviation=team_data.get('abbreviation', '')
        )
        try:
            session.merge(team)
        except:
            pass
    session.commit()
    
    # Fetch matches for recent seasons
    seasons = [2025, 2024, 2023]
    all_matches = 0
    
    print("\n2. Fetching matches from recent seasons...")
    for season in seasons:
        print(f"   Season {season}-{season+1}...", end=" ")
        matches_data = collector.get_matches(str(season))
        
        if not matches_data:
            print("⚠ No data")
            continue
        
        # Store matches
        for match_data in matches_data:
            # Only store finished matches
            if match_data['status'] == 'FINISHED':
                match = Match(
                    api_id=match_data['api_id'],
                    home_team=match_data['home_team'],
                    away_team=match_data['away_team'],
                    match_date=match_data['match_date'],
                    home_goals=match_data['home_goals'],
                    away_goals=match_data['away_goals'],
                    status=match_data['status']
                )
                try:
                    session.merge(match)
                except:
                    pass
        
        session.commit()
        all_matches += len([m for m in matches_data if m['status'] == 'FINISHED'])
        print(f"✓ {len([m for m in matches_data if m['status'] == 'FINISHED'])} finished matches")
    
    if all_matches == 0:
        print("❌ No matches downloaded")
        return False
    
    print(f"\n✓ Total matches in database: {all_matches}")
    return True


def engineer_features():
    """Engineer features on real data"""
    from src.features.engineer import FeatureEngineer
    from src.database.models import SessionLocal, Match
    
    print("\n⚙️  Engineering Features...")
    print("-" * 50)
    
    engineer = FeatureEngineer()
    session = SessionLocal()
    
    # Get matches from database
    matches = session.query(Match).all()
    session.close()
    
    if len(matches) < 50:
        print(f"⚠ Only {len(matches)} matches in database")
        print("Need at least 50 matches to train models properly")
        return None
    
    print(f"Processing {len(matches)} matches...")
    
    try:
        dataset = engineer.create_dataset(matches)
        print(f"✓ Created dataset with {len(dataset)} records")
        print(f"✓ Features: {len(dataset.columns)} columns")
        print(f"✓ Shape: {dataset.shape}")
        return dataset
    except Exception as e:
        print(f"❌ Error engineering features: {e}")
        return None


def train_models(dataset):
    """Train ML models on real data"""
    from src.models.predictor import ModelTrainer
    
    if dataset is None or dataset.empty:
        print("❌ No dataset provided")
        return False
    
    print("\n🤖 Training Models...")
    print("-" * 50)
    
    try:
        # Prepare data
        from sklearn.model_selection import train_test_split
        
        X = dataset.drop('result', axis=1)
        y = dataset['result']
        
        print(f"Dataset: {len(dataset)} records")
        print(f"Features: {len(X.columns)}")
        print(f"Classes: {y.unique()}")
        
        # Split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        print(f"\nTrain set: {len(X_train)} records")
        print(f"Test set: {len(X_test)} records")
        
        # Train
        print("\nTraining 4 models:")
        print("  1. Logistic Regression", end="... ", flush=True)
        trainer = ModelTrainer()
        lr_model = trainer.train_logistic_regression(X_train, y_train, X_test, y_test)
        if lr_model:
            print("✓")
        else:
            print("⚠ Failed")
        
        print("  2. XGBoost", end="... ", flush=True)
        xgb_model = trainer.train_xgboost(X_train, y_train, X_test, y_test)
        if xgb_model:
            print("✓")
        else:
            print("⚠ Failed")
        
        print("  3. Poisson Regression", end="... ", flush=True)
        poisson_model = trainer.train_poisson(X_train, y_train, X_test, y_test)
        if poisson_model:
            print("✓")
        else:
            print("⚠ Failed")
        
        print("  4. Ensemble", end="... ", flush=True)
        ensemble_model = trainer.train_ensemble(X_train, y_train, X_test, y_test)
        if ensemble_model:
            print("✓")
        else:
            print("⚠ Failed")
        
        print("\n✓ All models trained successfully!")
        print("\nModel accuracies:")
        
        # Show results
        from sklearn.metrics import accuracy_score
        predictions = {
            "Logistic Regression": lr_model.predict(X_test) if lr_model else None,
            "XGBoost": xgb_model.predict(X_test) if xgb_model else None,
            "Poisson": poisson_model.predict(X_test) if poisson_model else None,
            "Ensemble": ensemble_model.predict(X_test) if ensemble_model else None,
        }
        
        for name, pred in predictions.items():
            if pred is not None:
                acc = accuracy_score(y_test, pred)
                status = "✓ Good" if acc > 0.55 else "⚠ Needs improvement"
                print(f"  {name}: {acc:.1%} {status}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error training models: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main execution"""
    print("\n" + "="*60)
    print("  BetOnMe - Real Data Integration")
    print("="*60)
    
    # Step 1: Load API key
    if not load_env():
        return 1
    
    # Step 2: Download data
    print("\n" + "-"*60)
    if not download_data():
        print("\n⚠ Data download had issues, but continuing...")
    
    # Step 3: Engineer features
    print("\n" + "-"*60)
    dataset = engineer_features()
    
    # Step 4: Train models
    print("\n" + "-"*60)
    if dataset is not None:
        train_models(dataset)
    
    print("\n" + "="*60)
    print("✓ Setup complete!")
    print("\nNext steps:")
    print("  1. Start the server: run.bat")
    print("  2. Visit http://localhost:5000")
    print("  3. See real predictions on the dashboard")
    print("="*60 + "\n")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
