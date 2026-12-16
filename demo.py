from tracked import tracked_paragraph, accept_all, reject_all
B = "<w:rPr><w:b/></w:rPr>"
runs = [("The Supplier ", ""), ("shall", B), (" deliver the goods within 30 days of the order and may charge a late fee.", "")]
new = "The Supplier shall deliver the goods within 14 business days of the order and shall not charge a late fee."
xml, stats = tracked_paragraph(runs, new)
print("Word-level changes:", stats)
print("\nAccept all ->", accept_all(xml))
print("Reject all ->", reject_all(xml))
print("\nBold 'shall' kept its formatting:", "<w:b/></w:rPr><w:t xml:space=\"preserve\">shall</w:t>" in xml)
print("\nOOXML (first 400 chars):\n" + xml[:400] + "...")
