<?php
if ( ! defined( 'ABSPATH' ) ) { exit; }
$pit_services = array( 'structural-steel-detailing' => 'Structural Steel Detailing', '3d-steel-modeling' => '3D Steel Modeling', 'shop-erection-drawings' => 'Shop & Erection Drawings', 'bim-coordination' => 'BIM Coordination', 'connection-detailing' => 'Connection Detailing' );
?>
</main>
<footer class="pit-footer">
	<div class="pit-wrap pit-footer-grid">
		<div>
			<?php echo pit_brand( true ); ?>
			<p>India-based structural steel detailing and BIM services for steel fabricators, contractors and engineering professionals across the United States.</p>
		</div>
		<div>
			<h2>Quick Links</h2>
			<?php wp_nav_menu( array( 'theme_location' => 'footer', 'container' => false, 'depth' => 1, 'fallback_cb' => false ) ); ?>
		</div>
		<div>
			<h2>Our Services</h2>
			<ul>
			<?php foreach ( $pit_services as $slug => $label ) : ?>
				<li><a href="<?php echo esc_url( pit_url( $slug ) ); ?>"><?php echo esc_html( $label ); ?></a></li>
			<?php endforeach; ?>
			</ul>
		</div>
		<div>
			<h2>Contact</h2>
			<ul>
				<li>Email: <?php echo pit_contact_value( 'email' ); ?></li>
				<li>Phone: <?php echo pit_contact_value( 'phone' ); ?></li>
				<?php if ( get_theme_mod( 'pit_address' ) ) : ?><li><?php echo esc_html( get_theme_mod( 'pit_address' ) ); ?></li><?php endif; ?>
				<li>India, serving the United States</li>
				<li>LinkedIn: <?php echo pit_contact_value( 'linkedin' ); ?></li>
			</ul>
		</div>
	</div>
	<div class="pit-wrap pit-legal">
		<span>&copy; <?php echo esc_html( wp_date( 'Y' ) . ' ' . get_bloginfo( 'name' ) ); ?>. All rights reserved.</span>
		<span>
			<a href="<?php echo esc_url( pit_url( 'privacy-policy' ) ); ?>">Privacy Policy</a>
			<a href="<?php echo esc_url( pit_url( 'terms-and-conditions' ) ); ?>">Terms &amp; Conditions</a>
			<a href="<?php echo esc_url( pit_url( 'terms-and-conditions' ) . '#image-credits' ); ?>">Image Credits</a>
		</span>
	</div>
</footer>
<button class="pit-top" type="button" aria-label="Back to top" hidden>&uarr;</button>
<?php $pit_wa = preg_replace( '/\D/', '', (string) get_theme_mod( 'pit_whatsapp' ) ); if ( $pit_wa ) : ?>
<a class="pit-whatsapp" href="<?php echo esc_url( 'https://wa.me/' . $pit_wa ); ?>" target="_blank" rel="noopener">WhatsApp</a>
<?php endif; wp_footer(); ?>
</body>
</html>
