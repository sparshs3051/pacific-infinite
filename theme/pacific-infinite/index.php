<?php
if ( ! defined( 'ABSPATH' ) ) { exit; }
get_header();
if ( is_404() || ! have_posts() ) {
	echo '<section class="pit-section pit-center"><div class="pit-wrap"><h1>Page not found</h1><p>The page you requested is not available.</p><p><a class="pit-btn" href="' . esc_url( home_url( '/' ) ) . '">Back to Home</a></p></div></section>';
} else {
	echo '<section class="pit-section"><div class="pit-wrap pit-prose">';
	while ( have_posts() ) {
		the_post();
		echo '<h1>' . esc_html( get_the_title() ) . '</h1>';
		the_content();
	}
	echo '</div></section>';
}
get_footer();
