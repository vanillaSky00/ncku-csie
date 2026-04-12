# Single arXiv paper
python data_update.py --locator "https://arxiv.org/abs/2310.11511"

# Bare arXiv ID
python data_update.py --locator "2404.16130"

# Local PDF
python data_update.py --locator "data/raw/my_notes.pdf"

# Web URL
python data_update.py --locator "https://docs.anthropic.com/en/docs/about-claude/models"

# Batch from file (one per line, any mix of source types)
python data_update.py --file locators.txt

# All files in data/raw/
python data_update.py --dir data/raw/

# Full rebuild — clears index, reprocesses everything
python data_update.py --rebuild