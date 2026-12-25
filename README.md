

## Tags (pull request 3 by Asha)
Tag any saved item and find items by tag (app/Tags.java):

    Tags.addTag(7, "Urgent");     // -> [urgent]
    Tags.tagsOf(7);               // -> [urgent]
    Tags.find("urgent");          // -> [7]

Tags are the same in any case ("Urgent" = "urgent"), at most 10 per item.
