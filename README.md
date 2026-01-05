# Purpose
#### The general goal of this project was to create a selenium (headed) webscraper to look at a specific list of products across many different Home Depot store locations. Through doing this, we would be able to see the differences (if applicable) in product pricing for each store on our list.

## How it Works
#### In the repository there is the excel file called ref_book.xlsx - this is your control file. In this file there are two sheets we read from - skus and stores. On the skus sheet there are three columns, item_name, hd_skus, and lowes_skus (WIP). 

#### The operative column for which the python uses to look up items is the hd_skus column. This means if you wanted to add another product, you would add the sku here as an additional cell. To note, IT IS ABSOLUTELY IMPERATIVE THAT YOU ADD THE INTERNET SKU NUMBER as opposed to the store sku #. 
#### On the other hand the item_name column is read in, but its only used and joined as information output column when the program finishes.


#### On the stores page there is a similar setup - the operative columns here are the hd_store_num column and the lowes_store_num column. Once again, if you want to add a store, you simply add the store number in a cell at the bottom of the respective column. For Home Depot, you can find the store number via the store search.

## How to set up the Scraper
#### We will obviously need an IDE to run this in, hopefully you have VSCODE.

#### Option 1. 
#### Pull request.. if you're doing this, I'm fairly certain you don't need further explanation - just make sure to download the packages in the requirements.txt file, as well as the chromedriver below.

#### Option 2. 
#### Quite literally download (or copy and paste) all of these files into a folder you create on your desktop. This might be a bit more archaic, but you will probably understand a bit more about the program. You will still need to install the packages in the requirements.txt file which you can do using 'pip install -r requirements.txt', or by installing them one by one as errors pop up. I would recommend using a virtual environment as well.

### Chromedriver installation - 
#### Make sure you have chrome installed and updated to the latest version/

#### The main installation that cannot be found in the requirements.txt file is the chromedriver. Installation steps for that are as follows - 
#### 1. Navigate to https://googlechromelabs.github.io/chrome-for-testing/#stable and find the section of drivers under Stable
#### 2. Locate the chromedriver under the column 'Binary' and find the win64 version under 'platform'
#### 3. Copy and paste the url into a browser, this will download a zip file.
#### 4. Once this zip file is downloaded, drag to your desktop and unzip it.
#### 5. In this file is the chromedriver.exe, drag this file into your project folder. It will sit at the same top level as your main.py file and all other files.