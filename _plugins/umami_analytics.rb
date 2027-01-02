# Injects Umami cookieless analytics script before </head> on all rendered HTML pages.
Jekyll::Hooks.register [:pages, :documents], :post_render do |doc|
  next unless doc.output_ext == ".html" && doc.output.is_a?(String)

  umami = doc.site.config.dig("analytics", "umami")
  next unless umami.is_a?(Hash)

  website_id = umami["website_id"].to_s.strip
  script_url = umami["script_url"].to_s.strip
  script_url = "https://cloud.umami.is/script.js" if script_url.empty?
  next if website_id.empty?
  next if doc.output.include?(website_id)

  tag = %(<script defer src="#{script_url}" data-website-id="#{website_id}"></script>\n)
  doc.output = doc.output.sub(%r{</head>}i, "#{tag}</head>")
end
