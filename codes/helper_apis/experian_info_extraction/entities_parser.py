import helper_apis.experian_info_extraction.get_entities as get_entities
import re
import math
import json
# from resources.key import openapi_key
# from openai import AzureOpenAI

# client = AzureOpenAI(azure_endpoint="https://arya-openai.openai.azure.com/",
# api_version="2024-02-01",
# api_key=openapi_key)
    
class Parser:
    # Class attribute
	results = {}
	DEFAULT_WIDTH = 20
	DEFAULT_HEIGHT = 1
	WIDTH_OFFSET = 0
	HEIGHT_OFFSET = 0

	@staticmethod
	def get_entities_1(lines, anchor_patterns={},template=1,width_factor=None, height_factor=None, width_offset=None,height_offset=None):
		entities = ''
		if not width_factor:
			width_factor = Parser.DEFAULT_WIDTH
		if not height_factor:
			height_factor = Parser.DEFAULT_HEIGHT
		if not width_offset:
			width_offset = Parser.WIDTH_OFFSET
		if not height_offset:
			height_offset = Parser.HEIGHT_OFFSET

		try:
			entities = get_entities.get_entity(lines, anchor_patterns=anchor_patterns,width_factor=width_factor, height_factor=height_factor,width_offset=width_offset,height_offset=height_offset)
   
		except Exception as e:
			print (e, flush=True)
		return entities

	@staticmethod
	def replace_patterns(text, patterns, replace_with='', flags=re.I):
		for pattern in patterns:
			text = re.sub(pattern, replace_with, text, flags=flags)
		return text.strip()

	@staticmethod
	def regex_with_tolerance_multiple(text, patterns_with_mismatches):
		FLAG = False
		"""
		This function checks if any regex pattern in the list matches the given text with a specified tolerance of mismatches.

		:param text: The text data to search within.
		:param patterns_with_mismatches: A list of tuples where each tuple contains a regex pattern and the max mismatches allowed.
		:return: True if any pattern matches within the allowed mismatches, False otherwise.
		"""
		for regex_pattern, max_mismatches in patterns_with_mismatches:
			# Use re.finditer to find all matches of the pattern in the text
			matches = re.finditer(regex_pattern, text)

			for match in matches:
				matched_text = match.group()
				# Calculate mismatches by comparing lengths and content
				mismatches = sum(1 for a, b in zip(matched_text, regex_pattern) if a != b)
				mismatches += abs(len(matched_text) - len(regex_pattern))

				if mismatches <= max_mismatches:
					FLAG = True
					break
				# else:
				# 	FLAG = False

		return FLAG

	@staticmethod
	def template_classifier(self):
		return 1

	@staticmethod
	def get_vertical_dist(self, entity_lines_main, predbb):
		anchor_bb = entity_lines_main[0]['boundingBox']
		anchor_bb = list(map(lambda x: math.ceil(144*x), anchor_bb))
		anchorbb_center = (anchor_bb[1] + anchor_bb[7])//2
		predbb_center = (predbb[1] + predbb[7])//2
		dist = abs(anchor_bb[1]- predbb_center)
		return dist

	@staticmethod
	def find_valid_dob(text):
		# Define the regex pattern to match various date formats
		date_pattern = r'(JAN(?:UARY)?|FEB(?:RUARY)?|MAR(?:CH)?|APR(?:IL)?|MAY|JUN(?:E)?|JUL(?:Y)?|AUG(?:UST)?|SEP(?:TEMBER)?|OCT(?:OBER)?|NOV(?:EMBER)?|DEC(?:EMBER)?)\s*(\d{1,2}),?\s*(\d{4})'
		# Find all matches in the text
		matches = re.findall(date_pattern, text)
		# print(matches)
		valid_dates = []
		# Iterate through each match
		for match in matches:
			month = match[0]
			day = match[1].zfill(2)  # Ensure day has leading zero if needed
			year = match[2]
			# Validate the day based on the month
			if month.lower() in ["feb", "february"]:
				if (int(year) % 4 == 0 and int(year) % 100 != 0) or (int(year) % 400 == 0):  # Leap year check
					if not (1 <= int(day) <= 29):
						continue
				else:
					if not (1 <= int(day) <= 28):
						continue
			elif month.lower() in ["apr", "jun", "sep", "nov", "april", "june", "september", "november"]:
				if not (1 <= int(day) <= 30):
					continue
			else:
				if not (1 <= int(day) <= 31):
					continue
			# If date passes validation, add it to valid_dates list
			valid_dates.append(f"{month} {day}, {year}")		
		return valid_dates
	
	@staticmethod
	def extract_cais_blocks(lines):
		"""
		Extract ALL account blocks from CAIS document
		Returns: List of account block dictionaries
		"""
		blocks = []
		
		print("Starting CAIS block extraction...", flush=True)
		
		# Step 1: Find all "Company Name" anchors
		company_name_pattern = {'regex': [(r'Company Type', 1)]}
		all_company_names = get_entities.get_all_entities(
			lines, 
			anchor_patterns=company_name_pattern,
			width_factor=5,
			height_factor=1,
			iou_threshold=0.1
		)
		
		print(f"Found {len(all_company_names)} potential account blocks", flush=True)
		
		# Step 2: Filter to only CAIS blocks by checking for "Account Type" field
		# This ensures we're in an actual account block, not just random "Company Type" text
		valid_blocks = []
		for idx, (company_name_values, company_name_lines) in enumerate(all_company_names):
			if len(company_name_lines) == 0:
				continue
			
			anchor_y = min([line['boundingBox'][1] for line in company_name_lines])
			anchor_page = company_name_lines[0]['page']
			
			# Look for "Account Type" field within next 300 pixels to validate it's an account block
			has_account_type = any(
				line['page'] == anchor_page and 
				anchor_y <= line['boundingBox'][1] < anchor_y + 300 and  # ✅ Use <= to include anchor line
				'account type' in line['content'].lower()
				for line in lines
			)
			
			if has_account_type:
				valid_blocks.append((idx, company_name_values, company_name_lines))
		
		print(f"Filtered to {len(valid_blocks)} valid CAIS account blocks", flush=True)
		
		# Step 3: For each valid block, extract fields
		for block_idx, (original_idx, company_name_values, company_name_lines) in enumerate(valid_blocks):
			
			if len(company_name_lines) == 0:
				continue
			
			# Get Y-coordinate of this anchor
			anchor_y_start = min([line['boundingBox'][1] for line in company_name_lines])
			anchor_page = company_name_lines[0]['page']
			
			# Calculate block height
			if block_idx < len(valid_blocks) - 1:
				next_company_lines = valid_blocks[block_idx + 1][2]
				if len(next_company_lines) > 0 and next_company_lines[0]['page'] == anchor_page:
					next_anchor_y = min([line['boundingBox'][1] for line in next_company_lines])
					block_height = next_anchor_y - anchor_y_start
				else:
					block_height = 400
			else:
				block_height = 400
			
			# Filter lines to only this block region
			block_lines = [
				line for line in lines 
				if line['page'] == anchor_page
				and anchor_y_start <= line['boundingBox'][1] <= anchor_y_start + block_height
			]
			
			print(f"\n{'='*80}", flush=True)
			print(f"PROCESSING BLOCK {block_idx + 1}/{len(valid_blocks)}", flush=True)
			print(f"{'='*80}", flush=True)
			print(f"Block region: Y={anchor_y_start} to {anchor_y_start + block_height}, Page={anchor_page}", flush=True)
			print(f"Total lines in block: {len(block_lines)}", flush=True)
			
			# Print all block content
			print(f"\n--- BLOCK CONTENT (first 20 lines) ---", flush=True)
			for i, line in enumerate(block_lines[:20]):
				print(f"  Line {i+1}: '{line['content']}'", flush=True)
			if len(block_lines) > 20:
				print(f"  ... ({len(block_lines) - 20} more lines)", flush=True)
			
			# Initialize block dictionary
			block = {}
			
			# Extract fields with detailed logging
			print(f"\n--- FIELD EXTRACTION ---", flush=True)
			
			print(f"\nSearching for 'Company Type'...", flush=True)
			block['company_type'] = Parser.extract_field_value(block_lines, 'Company Type')
			print(f"   Result: {block['company_type']}", flush=True)
			
			print(f"\nSearching for 'Account Type'...", flush=True)
			block['account_type'] = Parser.extract_field_value(block_lines, 'Account Type')
			print(f"   Result: {block['account_type']}", flush=True)
			
			print(f"\nSearching for 'Credit Limit'...", flush=True)
			block['credit_limit'] = Parser.extract_field_value(block_lines, 'Credit Limit')
			print(f"   Result: {block['credit_limit']}", flush=True)
			
			print(f"\nSearching for 'Current Balance'...", flush=True)
			block['current_balance'] = Parser.extract_field_value(block_lines, 'Current Balance')
			print(f"   Result: {block['current_balance']}", flush=True)
			
			# Check if this block matches our criteria
			company_type_lower = (block.get('company_type') or '').lower()
			account_type_lower = (block.get('account_type') or '').lower()
			
			if 'bank' in company_type_lower and 'current' in account_type_lower:
				print(f"\nPOTENTIAL MATCH IN BLOCK {block_idx + 1}!", flush=True)
				print(f"   Company Type: {block.get('company_type')}", flush=True)
				print(f"   Account Type: {block.get('account_type')}", flush=True)
				print(f"   Credit Limit: {block.get('credit_limit')}", flush=True)
			
			print(f"\n--- BLOCK {block_idx + 1} SUMMARY ---", flush=True)
			print(f"Company Type: {block.get('company_type')}", flush=True)
			print(f"Account Type: {block.get('account_type')}", flush=True)
			print(f"Credit Limit: {block.get('credit_limit')}", flush=True)
			
			blocks.append(block)
		
		print(f"\n{'='*80}", flush=True)
		print(f"Total blocks extracted: {len(blocks)}", flush=True)
		print(f"{'='*80}\n", flush=True)
		return blocks

	@staticmethod
	def extract_field_value(block_lines, field_name):
		"""
		Extract field value using spatial ROI-based approach.
		Uses get_entity with proper width_factor to capture both label and value horizontally.
		"""
		import re
		
		print(f"   Searching for '{field_name}' using ROI approach...", flush=True)
		
		# Create anchor pattern for this specific field
		anchor_pattern = {'regex': [(field_name, 1)]}
		
		# Use get_entity with moderate width_factor to capture value in right column
		# Reduced from 20 to 8 for more precise extraction
		# Reduced height_factor to 1 to avoid capturing next field's value
		entity_list, entity_lines = get_entities.get_entity(
			block_lines,
			anchor_patterns=anchor_pattern,
			width_factor=8,   # Moderate width to capture value
			height_factor=1,  # Minimal height to avoid capturing multiple fields
			iou_threshold=0.1
		)
		
		if not entity_list:
			print(f"   ✗ Field '{field_name}' not found", flush=True)
			return None
		
		# Join all captured text
		captured_text = ' '.join(entity_list)
		print(f"   ✓ Captured text: '{captured_text}'", flush=True)
		
		# Extract value using regex - handle both normal and reversed order
		# Normal: "Account Type Current Accounts" 
		# Reversed: "Current Accounts Account Type"
		
		# Try normal order first: field_name followed by value
		pattern = re.compile(rf'{re.escape(field_name)}\s*:?\s*([^\n]+?)(?:\s+(?:Account Status|Total Status|CAIS File|Start Date|Payment|Repayment|Credit Limit|Mortgage|Flag|No\. of)|\s*$)', re.IGNORECASE)
		match = pattern.search(captured_text)
		
		if match:
			value = match.group(1).strip()
			print(f"   ✓ Extracted value: '{value}'", flush=True)
			return Parser.clean_field_value(value, field_name)
		
		# Try reversed order: value before field_name
		reversed_pattern = re.compile(rf'([^\n]+?)\s+{re.escape(field_name)}\s*$', re.IGNORECASE)
		match = reversed_pattern.search(captured_text)
		
		if match:
			value = match.group(1).strip()
			print(f"   ✓ Extracted value (reversed order): '{value}'", flush=True)
			return Parser.clean_field_value(value, field_name)
		
		# Fallback: try simpler pattern
		simple_pattern = re.compile(rf'{re.escape(field_name)}\s*:?\s*(.+)', re.IGNORECASE)
		match = simple_pattern.search(captured_text)
		if match:
			value = match.group(1).strip()
			value_words = value.split()[:5]
			value = ' '.join(value_words)
			print(f"   ✓ Extracted value (fallback): '{value}'", flush=True)
			return Parser.clean_field_value(value, field_name)
		
		print(f"   ✗ Could not parse value from captured text", flush=True)
		return None

	@staticmethod
	def clean_field_value(value, field_name):
		"""
		Clean and format the extracted field value.
		"""
		import re
		
		print(f"   → Raw value: '{value}'", flush=True)
		
		# Remove currency symbols
		value = re.sub(r'[£$€]', '', value)
		
		# Remove commas from numbers
		value = re.sub(r'(\d),(\d)', r'\1\2', value)
		
		# Special handling for specific fields
		if field_name == 'Credit Limit':
			# Extract just the number, ignore everything after
			number_match = re.search(r'(\d+)', value)
			if number_match:
				final_value = number_match.group(1)
				print(f"   → Cleaned value: '{final_value}'", flush=True)
				return final_value
		
		elif field_name == 'Company Type':
			# Remove common field labels that got captured
			stop_words = ['Account Type', 'Account Status', 'Current Balance', 'Credit Limit', 'Total Status', 'CAIS File', 'Payment Frequency', 'Start Date']
			for stop_word in stop_words:
				if stop_word in value:
					parts = value.split(stop_word)
					# If split creates empty first part, take second part
					if parts[0].strip():
						value = parts[0].strip()
					elif len(parts) > 1 and parts[1].strip():
						value = parts[1].strip()
					break
		
		elif field_name == 'Account Type':
			# Remove common field labels
			stop_words = ['Current Balance', 'Account Status', 'Credit Limit', 'Total Status', 'CAIS File', 'Payment Frequency', 'Start Date', 'Monthly Payment']
			for stop_word in stop_words:
				if stop_word in value:
					parts = value.split(stop_word)
					# If split creates empty first part, take second part
					if parts[0].strip():
						value = parts[0].strip()
					elif len(parts) > 1 and parts[1].strip():
						value = parts[1].strip()
					break
		
		elif field_name == 'Current Balance':
			# Extract just the number
			number_match = re.search(r'(\d+)', value)
			if number_match:
				final_value = number_match.group(1)
				print(f"   → Cleaned value: '{final_value}'", flush=True)
				return final_value
		
		value = value.strip()
		print(f"   → Cleaned value: '{value}'", flush=True)
		return value if value else None

	@staticmethod
	def filter_bank_current_accounts(blocks):
		"""
		Filter for unique Bank + Current accounts combination
		Returns: (credit_limit_value, is_unique_flag)
		"""
		filtered = []
		
		print("\nFiltering for Bank + Current Accounts...", flush=True)
		
		for idx, block in enumerate(blocks):
			company_type = (block.get('company_type') or '').lower()
			account_type = (block.get('account_type') or '').lower()
			
			print(f"Block {idx + 1}: Checking - Company Type: '{company_type}', Account Type: '{account_type}'", flush=True)
			
			# Check if both conditions match
			is_bank = 'bank' in company_type
			is_current = 'current' in account_type and 'account' in account_type
			
			if is_bank and is_current:
				print(f"  ✓ MATCH FOUND: Credit Limit = {block.get('credit_limit')}", flush=True)
				filtered.append(block)
				
				# Early exit optimization: if we already have 2+ matches, stop checking
				if len(filtered) >= 2:
					print(f"✗ Multiple matches found ({len(filtered)}). Returning None immediately.", flush=True)
					return (None, False)
		
		print(f"\nTotal Bank + Current Account matches: {len(filtered)}", flush=True)
		
		# Apply uniqueness logic
		if len(filtered) == 1:
			credit_limit = filtered[0].get('credit_limit')
			print(f"✓ UNIQUE match found. Returning credit limit: {credit_limit}", flush=True)
			return (credit_limit, True)
		elif len(filtered) == 0:
			print("✗ No Bank + Current Account found", flush=True)
			return (None, False)
		else:
			# This shouldn't be reached due to early exit, but keep for safety
			print(f"✗ Multiple matches found ({len(filtered)}). Returning None.", flush=True)
			return (None, False)

	# @staticmethod
	# def extract_information(text):
	# 	if Parser.regex_with_tolerance_multiple(text, [(r'Electric', 1), (r'ELECTRIC', 1)]):
	# 		prompt = """You are a text extraction expert. Extract the following information from the text provided. Ensure no extraneous text is included. If an attribute is not found, leave it blank.

	# 		1. Name: Extract the name of the person the bill is for
	# 		2. Address: Address: Extract the address of the person the bill is addressed to and not the company
			
	# 		Example response format:
	# 		Name: [Name]
	# 		Address: [Address]
			
	# 		Here is the text:
	# 		"""
			
	# 		# Add the text to be analyzed
	# 		prompt += text
			
	# 		# Assume using a function like openai.Completion.create() to call the model
	# 		response = client.completions.create(
	# 			model="model_002",
	# 			prompt=prompt,
	# 			temperature=0,
	# 			max_tokens=50
	# 		)
			
	# 		extracted_info = response.choices[0].text.strip()

	# 		# Process the extracted information
	# 		results = {}
	# 		for line in extracted_info.split('\n'):
	# 			if ':' in line:
	# 				attr, value = line.split(':', 1)
	# 				results[attr.strip()] = value.strip()
     
	# 		# Transforming keys to lowercase and replacing spaces with underscores
	# 		transformed_data = {key.lower().replace(' ', '_'): value for key, value in results.items()}

	# 		return transformed_data

	# 	else:
	# 		return "Incorrect Document Uploaded!"