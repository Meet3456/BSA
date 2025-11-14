from glob import glob
import json
from pprint import pprint
import regex

def get_orientation(bb):
	x1,y1,x2,y2,x3,y3,x4,y4 = bb
	if abs(x2-x1) > abs(y2-y1):
		orient = 'horizontal'
		if x2-x1 > 0:
			direction = 'right'
		else:
			direction = 'left'

	if abs(x2-x1) < abs(y2-y1):
		orient = 'vertical'
		if y1-y2 > 0:
			direction = 'upward'
		else:
			direction = 'downward'

	return [orient, direction]

def get_anchor_roi(anchor_azure_bb, anchor_orientation, width_factor=5, height_factor=10, width_offset=0, height_offset=0):

	x1,y1,x2,y2,x3,y3,x4,y4 = anchor_azure_bb
	
	an_x1 = min(x1,x2,x3,x4)
	an_x2 = max(x1,x2,x3,x4)
	an_y1 = min(y1,y2,y3,y4)
	an_y2 = max(y1,y2,y3,y4)

	if 'horizontal' in anchor_orientation and 'right' in anchor_orientation:
		width = abs(an_x2 - an_x1)*width_factor
		width_offset = abs(an_x2 - an_x1)*width_offset
		height = abs(an_y2 - an_y1)*height_factor
		height_offset = abs(an_y2 - an_y1)*height_offset

		en_x1 = an_x1 - width_offset
		en_x2 = an_x1 + width
		en_y1 = an_y1 - height_offset
		en_y2 = an_y1 + height

	elif 'horizontal' in anchor_orientation and 'left' in anchor_orientation:
		width = abs(an_x2 - an_x1)*width_factor
		width_offset = abs(an_x2 - an_x1)*width_offset
		height = abs(an_y2 - an_y1)*height_factor
		height_offset = abs(an_y2 - an_y1)*height_offset

		en_x1 = an_x1 - width
		en_x2 = an_x1 + width_offset
		en_y1 = an_y1 - height_offset
		en_y2 = an_y1 + height

	elif 'vertical' in anchor_orientation and 'upward' in anchor_orientation:
		width = abs(an_y2 - an_y1)*width_factor
		width_offset = abs(an_y2 - an_y1)*width_offset
		height = abs(an_x2 - an_x1)*height_factor
		height_offset = abs(an_x2 - an_x1)*height_offset

		en_x1 = an_x1 - height_offset
		en_x2 = an_x1 + height
		en_y1 = an_y2 - width 
		en_y2 = an_y2 + width_offset

	elif 'vertical' in anchor_orientation and 'downward' in anchor_orientation:
		width = abs(an_y2 - an_y1)*width_factor
		width_offset = abs(an_y2 - an_y1)*width_offset
		height = abs(an_x2 - an_x1)*height_factor
		height_offset = abs(an_x2 - an_x1)*height_offset

		en_x1 = an_x2 - height
		en_x2 = an_x2 + height_offset
		en_y1 = an_y1 - width_offset
		en_y2 = an_y1 + width

	# print(en_x1, en_y1, en_x2, en_y2)
	return(en_x1, en_y1, en_x2, en_y2)

# def get_iou(anchor_bb, test_azure_bb):
def get_iou(test_azure_bb, anchor_bb):
	x1,y1,x2,y2,x3,y3,x4,y4 = test_azure_bb
	test_x1 = min(x1,x2,x3,x4)
	test_x2 = max(x1,x2,x3,x4)
	test_y1 = min(y1,y2,y3,y4)
	test_y2 = max(y1,y2,y3,y4)

	en_x1, en_y1, en_x2, en_y2 = anchor_bb

	assert test_x1 <= test_x2
	assert test_y1 <= test_y2
	assert en_x1 <= en_x2
	assert en_y1 <= en_y2

	# determine the coordinates of the intersection rectangle
	x_left = max(test_x1, en_x1)
	y_top = max(test_y1, en_y1)
	x_right = min(test_x2, en_x2)
	y_bottom = min(test_y2, en_y2)

	if x_right < x_left or y_bottom < y_top:
		return 0.0

	# The intersection of two axis-aligned bounding boxes is always an
	# axis-aligned bounding box
	intersection_area = (x_right - x_left) * (y_bottom - y_top)

	# compute the area of both AABBs
	bb1_area = (test_x2 - test_x1) * (test_y2 - test_y1)
	bb2_area = (en_x2 - en_x1) * (en_y2 - en_y1)

	# compute the intersection over union by taking the intersection
	# area and dividing it by the sum of prediction + ground-truth
	# areas - the interesection area
	# iou = intersection_area / float(bb1_area + bb2_area - intersection_area)
	iou = intersection_area / float(bb1_area)
	assert iou >= 0.0
	assert iou <= 1.0
	return iou

def text_match(patterns, reference_texts, ed=3):
	'''
	patterns = {'exact': ['entity'], 'regex': [r'A\w{1,6}ss']}
	'''
	match_flag = False
	matched_text = ('','')

	for reference_text in reference_texts:
		if match_flag: break
		for match_type in patterns:
			if match_type == 'regex':
				for query, ed in patterns[match_type]:
					
					ed_match = regex.findall(r'(%s){e<=%d}'%(query, ed), reference_text, flags=regex.I)
					# print (reference_text, ed_match, query, '----'*10, flush=True)

					if len(ed_match) > 0:
						match_flag = True
						matched_text = ed_match[0]
						break
	return matched_text

def field_match_filter(patterns, reference_text, ed=3):
	'''
	patterns = {'exact': ['entity'], 'regex': [r'A\w{1,6}ss']}
	'''
	match_flag = False

	for match_type in patterns:
		if match_type == 'exact':
			for query in patterns[match_type]:
				if query in reference_text:
					match_flag = True
		if match_type == 'regex':
			for query, ed in patterns[match_type]:
				
				ed_match = regex.findall(r'(%s){e<=%d}'%(query, ed), reference_text, flags=regex.I)

				# if len(re.findall(query, reference_text)) > 0:
				if len(ed_match) > 0:
					match_flag = True

		if match_type == 'not_match_regex':
			for query, ed in patterns[match_type]:
				
				ed_match = regex.findall(r'(%s){e<=%d}'%(query, ed), reference_text, flags=regex.I)

				# if len(re.findall(query, reference_text)) > 0:
				if len(ed_match) > 0:
					match_flag = False
		if match_flag: break

	return match_flag

def get_all_entities(lines, anchor_patterns=None, width_factor=1, height_factor=2, 
                     width_offset=0, height_offset=0, iou_threshold=0):
    """
    Modified version that extracts from ALL anchor occurrences, not just first.
    Returns: List of tuples [(entity_list, entity_lines_list), ...]
    """
    
    # Find ALL matching anchor lines (not just first)
    anchor_lines = list(filter(lambda x: field_match_filter(anchor_patterns, x['content']), lines))
    
    all_entities = []
    
    # Loop through EACH anchor
    for anchor_line in anchor_lines:
        entity = []
        entity_lines_list = []
        
        anchor_bb = anchor_line['boundingBox']
        anchor_page = anchor_line['page']
        
        # Get orientation
        orient = get_orientation(anchor_bb)
        orient = '_'.join(orient)
        
        # Calculate ROI for this specific anchor
        roi_bb = get_anchor_roi(
            anchor_bb, orient, 
            width_factor=width_factor, 
            height_factor=height_factor,
            width_offset=width_offset, 
            height_offset=height_offset
        )
        
        # Extract entities within this ROI
        for line in lines:
            if anchor_page == line['page']:
                iou = get_iou(line['boundingBox'], roi_bb)
                if iou > iou_threshold:
                    entity.append(line['content'])
                    entity_lines_list.append({
                        'content': line['content'], 
                        'boundingBox': line['boundingBox'], 
                        'page': line['page']
                    })
        
        all_entities.append((entity, entity_lines_list))
    
    return all_entities

def get_entity(lines, anchor_patterns=None, width_factor=1, height_factor=2, width_offset=0, height_offset=0,iou_threshold = 0):
	words_list = []
	# lines = []
	# paras = azure_results['analyzeResult']['pages']
	# for page_no,para in enumerate(paras):
	# 	lines += list(map(lambda x: {'content':x.get('content'), 'boundingBox': x.get('boundingBox'), 'page':page_no}, para['lines']))
		# print (lines, 222222222222222222222222222222, flush=True)
		# for l in para['lines']:
		# 	for w in l['words']:
		# 		words_list.append({'lines': w['content'], 'bb': w['boundingBox'], 'page':page_no})

	entity = []
	entity_lines_list = []
	# entity_lines = list(filter(lambda x: field_match_filter(anchor_patterns ,x['lines']),words_list))
	entity_lines = list(filter(lambda x: field_match_filter(anchor_patterns ,x['content']),lines))
	# print (words_list,'\n','-----------'*20)
	# print (entity_lines, '*************************888888', flush=True)
	if len(entity_lines)>0:
		anchor_bb = entity_lines[0]['boundingBox']
		anchor_page = entity_lines[0]['page']
		orient = get_orientation(anchor_bb)
		# print ('00000000000000000000000000000000', orient, flush=True)
		orient = '_'.join(orient)

		# print (width_offset, '---------'*10)
		anchor_bb = get_anchor_roi(anchor_bb, orient, width_factor=width_factor, height_factor=height_factor, width_offset=width_offset, height_offset=height_offset)

		# 
		# start_point = (anchor_bb[0], anchor_bb[1])
		# end_point = (anchor_bb[2], anchor_bb[3])
		# color = (255, 0, 0) 
		# thickness = 2
		# image = cv2.rectangle(image, start_point, end_point, color, thickness)

		# image = cv2.resize(image, (760, 640)) 
		# cv2.imshow(orient, image)
		# cv2.waitKey()
		# cv2.destroyAllWindows()

		###### Find in either words or lines ##################
		# for attributes in words_list:
		# print ('\n\n\n', flush=True)
		for attributes in lines:
			if anchor_page == attributes['page']:
				# iou = get_iou(anchor_bb, attributes['boundingBox'])
				iou = get_iou(attributes['boundingBox'],anchor_bb)
				# print("Iou is ========",iou,flush=True)
				# print (attributes, entity_lines[0], anchor_bb ,entity, 'XXXXXXXX'*10, iou, flush=True)
				if iou > iou_threshold:
					# print(f"Iou is ========{iou} > {iou_threshold} {attributes['content']}",flush=True)
					entity.append(attributes['content'])
					entity_lines_list.append({'content': attributes['content'], 'boundingBox': attributes['boundingBox'], 'page':attributes['page']})
	return entity, entity_lines_list


if __name__ == '__main__':
	import sys
	json_paths = sorted(glob(sys.argv[-1]+'/*.json'))
	for j_file in json_paths:
		try:
			# if '5860' not in j_file:
			# 	continue
			# image_file = '../passport_images/%s.jpeg'%(Path(j_file).stem)
			# image_file = '../aadhar_images/%s.jpeg'%(Path(j_file).stem)
			azure_results = json.load(open(j_file))
			
			print ('====='*30,'\n',j_file, '\n')
			# anchor_patterns = {'regex': [(r'father', 1), (r'Legal Guardian',4), (r'Guardian', 1), (r'Legal',1)]}
			# anchor_patterns = {'regex': [(r'name of mother', 3)], 'not_match_regex':[('father', 1), ('guardian',1), ('legal',1), ('REQUIRE',1)]}
			# anchor_patterns = {'regex': [(r'place of issue',2)]}
			anchor_patterns = {'regex': [(r'GSTIN',0)]}
			entity = get_entity(azure_results, anchor_patterns=anchor_patterns,width_factor=100, height_factor=10)
			# entity = get_entity(azure_results, anchor_patterns=anchor_patterns,width_factor=100, height_factor=1)
			# temp_entity = [i.lower() for i in entity]
			#entity = " ".join(entity)
			#entity = re.sub(r'[^\x00-\x7f]',"", entity)
			print (entity)
			# entity = entity[entity_index: pincode_index]
			#entity = list(filter(lambda x: x.isupper(),entity))
			print (f"postprocessed: {entity[1]}")
			# image = cv2.imread(image_file)
			# image = cv2.resize(image, (760, 640)) 
			# cv2.imshow('orient', image)
			# cv2.waitKey()
			# cv2.destroyAllWindows()
		except Exception as e:
			print (e)