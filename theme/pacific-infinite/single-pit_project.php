<?php
if ( ! defined( 'ABSPATH' ) ) { exit; }
get_header();
while ( have_posts() ) :
	the_post();
	$sector = wp_get_post_terms( get_the_ID(), 'pit_sector', array( 'fields' => 'names' ) );
	?>
	<section class="pit-hero pit-hero-plain"><div class="pit-wrap">
		<nav class="pit-crumbs" aria-label="Breadcrumb"><a href="<?php echo esc_url( home_url( '/' ) ); ?>">Home</a> <span>&rsaquo;</span> <a href="<?php echo esc_url( pit_url( 'projects' ) ); ?>">Projects</a> <span>&rsaquo;</span> <span aria-current="page"><?php the_title(); ?></span></nav>
		<h1><?php the_title(); ?></h1>
	</div></section>
	<section class="pit-section"><div class="pit-wrap pit-project-body">
		<?php if ( has_post_thumbnail() ) { echo '<p>'; the_post_thumbnail( 'large' ); echo '</p>'; } ?>
		<ul class="pit-meta">
			<?php if ( $sector && ! is_wp_error( $sector ) ) { echo '<li><strong>Project type:</strong> ' . esc_html( implode( ', ', $sector ) ) . '</li>'; } ?>
			<?php foreach ( pit_project_fields() as $key => $label ) {
				$value = get_post_meta( get_the_ID(), $key, true );
				if ( $value ) { echo '<li><strong>' . esc_html( $label ) . ':</strong> ' . nl2br( esc_html( $value ) ) . '</li>'; }
			} ?>
		</ul>
		<?php the_content(); ?>
		<p><a class="pit-btn" href="<?php echo esc_url( pit_url( 'contact-us' ) . '#enquiry' ); ?>">Discuss a Similar Project</a></p>
	</div></section>
	<?php
endwhile;
get_footer();
