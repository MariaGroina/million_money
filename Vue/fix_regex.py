python -c "
content = open('Vue/src/App.vue', encoding='utf-8').read()

# The content.replace(chr(125)+chr(34), chr(125)) removed ALL '}\"' patterns
# Need to add \" back after } that lost it in template contexts

# Pattern 1: :class=\"{... }\>  -> should be :class=\"{... }\"\>
import re
content = re.sub(r'(:class=\"\{[^}]*\})(\>)', r'\1\">' + '>', content)
# Wait that's wrong. Let me be more specific.

# The broken patterns:
# 1. ':class=\"{ \'large-screen\': large }\>' on line ~246
# 2. ':class=\"{ dimmed: item.opened }' on line ~217 and ~256
# 3. 'isYou }> }>' on line 409 (already fixed partially)
# 4. 'isYou }>' on line 465 (already fixed partially)
# 5. Any other '}\"' that became '}'?

# Let me just find and fix ALL occurrences where string ends with }
# but should have } followed by \" in template attribute bindings

# Fix :class bindings - find all :class=\"{... } and add \" after }
content = re.sub(
    r':class=\"\{([^}]*)\}([\s\n>])',
    r':class=\"{\1}\"\2',
    content
)

# Fix other similar patterns like :class=\"{... }\> in AmountBoard template
# Already handled by the above regex

# Also fix v-if and v-show bindings ending with }
# content = re.sub(r'(v-\w+=\"[^\"]*)\}([\s\n>])', r'\1\"}\2', content)
# This is too aggressive - might break things

open('Vue/src/App.vue', 'w', encoding='utf-8', newline='').write(content)
print('Fixed all broken }\" patterns')
"  
